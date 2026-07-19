#!/usr/bin/env python3
"""Validate the generated atlas without third-party dependencies."""
from __future__ import annotations

import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CONTENT = ROOT / "content"
SITE_URL = "https://ldamoredev.github.io/blockchain-notes"
LOCALES = ("en", "es")
SECTION = "blockchain"


class DocumentParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.body: dict[str, str] = {}
        self.ids: set[str] = set()
        self.refs: list[tuple[str, str, str]] = []
        self.canonicals: list[str] = []
        self.alternates: dict[str, str] = {}
        self.meta: dict[str, list[str]] = {}
        self.classes: set[str] = set()
        self.title_parts: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs_raw: list[tuple[str, str | None]]) -> None:
        attrs = {key: value or "" for key, value in attrs_raw}
        if tag == "html":
            self.html_lang = attrs.get("lang", "")
        if tag == "body":
            self.body = attrs
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        self.classes.update(attrs.get("class", "").split())
        for attr in ("href", "src"):
            if attr in attrs:
                self.refs.append((tag, attr, attrs[attr]))
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href", ""))
        if tag == "link" and attrs.get("rel") == "alternate" and attrs.get("hreflang"):
            self.alternates[attrs["hreflang"]] = attrs.get("href", "")
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta.setdefault(key, []).append(attrs.get("content", ""))
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)

    @property
    def title(self) -> str:
        return "".join(self.title_parts).strip()


def published_markdown(root: Path) -> list[Path]:
    paths = []
    for path in sorted(root.rglob("*.md")):
        raw = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^draft:\s*true\s*$", raw, re.IGNORECASE):
            paths.append(path)
    return paths


def real_overlay(path: Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    if re.search(r"(?m)^(?:translation:\s*stale|draft:\s*true)\s*$", raw, re.IGNORECASE):
        return False
    parts = re.split(r"^---\s*$", raw, maxsplit=2, flags=re.MULTILINE)
    return len(parts) == 3 and bool(parts[2].strip())


def parse_html(path: Path) -> DocumentParser:
    parser = DocumentParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def local_target(source: Path, value: str) -> tuple[Path | None, str]:
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith(("mailto:", "data:", "javascript:")):
        return None, ""
    raw_path = unquote(parsed.path)
    if not raw_path:
        return source, unquote(parsed.fragment)
    target = SITE / raw_path.lstrip("/") if raw_path.startswith("/") else source.parent / raw_path
    target = target.resolve()
    try:
        target.relative_to(SITE.resolve())
    except ValueError:
        return Path("/__outside_site__"), unquote(parsed.fragment)
    if raw_path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target, unquote(parsed.fragment)


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if len(data) != 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return 0, 0
    return struct.unpack(">II", data[16:24])


def main() -> int:
    errors: list[str] = []
    required = (
        "index.html", "robots.txt", "sitemap.xml", "site.webmanifest", ".nojekyll",
        "favicon.svg", "apple-touch-icon.png", "assets/atlas.css", "assets/search.js",
        "assets/icon-192.png", "assets/icon-512.png", "assets/og-image.svg", "assets/og-image.png",
        "en/index.html", "es/index.html", "en/search.json", "es/search.json",
    )
    for rel in required:
        if not (SITE / rel).exists():
            errors.append(f"missing generated artifact: site/{rel}")
    if errors:
        for error in errors:
            print(f"[error] {error}", file=sys.stderr)
        return 1

    canonical = published_markdown(CONTENT / "en" / SECTION)
    canonical_rel = {path.relative_to(CONTENT / "en") for path in canonical}
    overlays = [
        path for path in published_markdown(CONTENT / "es" / SECTION)
        if real_overlay(path) and path.relative_to(CONTENT / "es") in canonical_rel
    ]
    overlay_rel = {path.relative_to(CONTENT / "es") for path in overlays}
    branch_indexes = [path for path in canonical if len(path.relative_to(CONTENT / "en" / SECTION).parts) == 2 and path.name == "index.md"]
    atomic = [path for path in canonical if len(path.relative_to(CONTENT / "en" / SECTION).parts) == 2 and path.name != "index.md"]
    candidate_total = 0
    for path in branch_indexes:
        raw = path.read_text(encoding="utf-8")
        match = re.search(r"(?ims)^##\s+Candidate Note Roadmap\s*$\n(.*?)(?=^##\s+|\Z)", raw)
        candidates = re.findall(r"(?m)^-\s+`([^`]+)`\s+—\s+", match.group(1) if match else "")
        candidate_total += len(candidates)
        if len(candidates) != 8:
            errors.append(f"{path.relative_to(ROOT)}: expected 8 candidate notes, found {len(candidates)}")
    if len(canonical) != 33:
        errors.append(f"skeleton must contain 33 canonical pages, found {len(canonical)}")
    if len(overlays) != 15:
        errors.append(f"skeleton must contain 15 real ES overlays, found {len(overlays)}")
    if len(branch_indexes) != 18:
        errors.append(f"skeleton must contain 18 branch indexes, found {len(branch_indexes)}")
    if atomic:
        errors.append(f"skeleton must contain 0 atomic branch notes, found {len(atomic)}")
    if candidate_total != 144:
        errors.append(f"skeleton must contain 144 planned candidates, found {candidate_total}")

    html_paths = sorted(SITE.rglob("*.html"))
    expected_html = 1 + 2 * (len(canonical) + 1) + len(canonical)
    if len(html_paths) != expected_html:
        errors.append(f"expected {expected_html} generated HTML files, found {len(html_paths)}")
    docs = {path.resolve(): parse_html(path) for path in html_paths}
    for path, doc in docs.items():
        rel = path.relative_to(SITE.resolve()).as_posix()
        if not doc.html_lang:
            errors.append(f"{rel}: missing html lang")
        if not doc.title:
            errors.append(f"{rel}: missing title")
        if rel in {"en/index.html", "es/index.html"} and "state-transition-map" not in doc.classes:
            errors.append(f"{rel}: home must contain the transaction-to-finality schematic")
        if "unresolved-link" in doc.classes:
            errors.append(f"{rel}: contains unresolved-link")
        if len(doc.canonicals) != 1:
            errors.append(f"{rel}: expected one canonical, found {len(doc.canonicals)}")
        for tag, attr, value in doc.refs:
            if not value:
                errors.append(f"{rel}: empty {tag}[{attr}]")
                continue
            parsed_ref = urlsplit(value)
            if not parsed_ref.scheme and not parsed_ref.netloc and ".md" in parsed_ref.path:
                errors.append(f"{rel}: generated link still targets Markdown: {value}")
            target, fragment = local_target(path, value)
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{rel}: missing local target for {value}")
                continue
            if fragment:
                target_doc = docs.get(target.resolve())
                if target.suffix == ".html" and target_doc and fragment not in target_doc.ids:
                    errors.append(f"{rel}: missing fragment #{fragment} in {target.relative_to(SITE)}")

        parts = Path(rel).parts
        if parts and parts[0] in LOCALES and rel.endswith(".html"):
            locale = parts[0]
            is_home = rel == f"{locale}/index.html"
            is_redirect = len(parts) > 1 and parts[0] not in LOCALES
            if not is_redirect:
                expected_content = locale
                content_rel = Path(*parts[1:]).with_suffix(".md") if not is_home else None
                translated = is_home or locale == "en" or content_rel in overlay_rel
                if locale == "es" and not translated:
                    expected_content = "en"
                    if doc.html_lang != "en" or doc.body.get("data-content-locale") != "en":
                        errors.append(f"{rel}: fallback must declare English content")
                    if doc.body.get("data-locale") != "es":
                        errors.append(f"{rel}: fallback must preserve Spanish UI locale")
                    if doc.meta.get("robots") != ["noindex, follow"]:
                        errors.append(f"{rel}: fallback must be noindex, follow")
                    if "translation-pending" not in doc.classes:
                        errors.append(f"{rel}: fallback notice is missing")
                    if "es" in doc.alternates:
                        errors.append(f"{rel}: fallback must not advertise a false ES hreflang")
                    expected_canonical = f"{SITE_URL}/en/{'/'.join(parts[1:])}"
                else:
                    if doc.html_lang != expected_content or doc.body.get("data-content-locale") != expected_content:
                        errors.append(f"{rel}: native page locale metadata is inconsistent")
                    if doc.meta.get("robots", [""])[0].startswith("noindex"):
                        errors.append(f"{rel}: native page must be indexable")
                    expected_canonical = f"{SITE_URL}/{locale}/" if is_home else f"{SITE_URL}/{rel}"
                if doc.canonicals and doc.canonicals[0] != expected_canonical:
                    errors.append(f"{rel}: canonical mismatch ({doc.canonicals[0]} != {expected_canonical})")

    for locale in LOCALES:
        search_path = SITE / locale / "search.json"
        try:
            entries = json.loads(search_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{search_path.relative_to(ROOT)}: invalid JSON ({exc})")
            continue
        if not isinstance(entries, list) or len(entries) != len(canonical):
            errors.append(f"{search_path.relative_to(ROOT)}: expected {len(canonical)} entries")
            continue
        required_fields = {"title", "url", "branch", "group", "kind", "description", "text", "content_language", "translation_status"}
        for index, entry in enumerate(entries):
            missing = required_fields - set(entry)
            if missing:
                errors.append(f"{search_path.relative_to(ROOT)}[{index}]: missing {sorted(missing)}")
        fallback_entries = sum(entry.get("translation_status") == "fallback" for entry in entries)
        expected_fallbacks = 0 if locale == "en" else len(canonical) - len(overlays)
        if fallback_entries != expected_fallbacks:
            errors.append(f"{search_path.relative_to(ROOT)}: expected {expected_fallbacks} fallback entries, found {fallback_entries}")

    manifest = json.loads((SITE / "site.webmanifest").read_text(encoding="utf-8"))
    if manifest.get("background_color") != "#090D12" or manifest.get("theme_color") != "#D8A84E":
        errors.append("site.webmanifest: brand colors are incorrect")
    if any("maskable" in icon.get("purpose", "") for icon in manifest.get("icons", [])):
        errors.append("site.webmanifest: maskable purpose claimed without a dedicated safe-area asset")

    for rel, expected in {
        "apple-touch-icon.png": (180, 180),
        "assets/icon-192.png": (192, 192),
        "assets/icon-512.png": (512, 512),
        "assets/og-image.png": (1200, 630),
    }.items():
        actual = png_dimensions(SITE / rel)
        if actual != expected:
            errors.append(f"site/{rel}: expected {expected[0]}x{expected[1]}, found {actual[0]}x{actual[1]}")

    try:
        sitemap_root = ET.parse(SITE / "sitemap.xml").getroot()
        urls = [node.text or "" for node in sitemap_root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        expected_urls = 1 + len(LOCALES) + len(canonical) + len(overlays)
        if len(urls) != expected_urls or len(set(urls)) != len(urls):
            errors.append(f"sitemap.xml: expected {expected_urls} unique URLs, found {len(urls)}")
        fallback_urls = {
            f"{SITE_URL}/es/{path.relative_to(CONTENT / 'en').with_suffix('.html').as_posix()}"
            for path in canonical if path.relative_to(CONTENT / "en") not in overlay_rel
        }
        leaked = sorted(fallback_urls.intersection(urls))
        if leaked:
            errors.append(f"sitemap.xml: fallback URLs must be absent ({len(leaked)} leaked)")
    except ET.ParseError as exc:
        errors.append(f"sitemap.xml: invalid XML ({exc})")

    css = (SITE / "assets" / "atlas.css").read_text(encoding="utf-8")
    for color in ("#090D12", "#111821", "#17212C", "#293746", "#D8A84E", "#42C7B9", "#5DA9FF", "#8B7CF6", "#4CD28A", "#F06D78", "#E7EDF4", "#8B99A8"):
        if color not in css:
            errors.append(f"atlas.css: required palette color absent: {color}")
    for color in ("#F3EEE3", "#EAE2D4", "#FFFBF3", "#CFC0AA", "#211E19", "#955717", "#17786F", "#2367A2"):
        if color not in css:
            errors.append(f"atlas.css: required light-theme color absent: {color}")
    for obsolete_color in ("#f4f7f1", "#eaf0e5", "#4d781c"):
        if obsolete_color in css:
            errors.append(f"atlas.css: residual WASM light-theme color present: {obsolete_color}")

    generated_text = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in html_paths)
    for stale_brand in ("Compiled Intelligence", "wasm-ai/index.html", "wasm-ai-notes · v0 map"):
        if stale_brand in generated_text:
            errors.append(f"generated HTML contains residual base-atlas branding: {stale_brand}")

    if errors:
        for error in errors:
            print(f"[error] {error}", file=sys.stderr)
        print(f"Validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(
        f"Validated {len(html_paths)} HTML files, {len(canonical)} canonical pages, "
        f"{len(overlays)} ES overlays, {len(canonical) - len(overlays)} visible fallbacks, "
        f"{len(branch_indexes)} branches, {candidate_total} planned candidates, "
        f"0 atomic notes, and all local links/assets."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
