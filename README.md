# Blockchain Engineering Atlas

**State, Protocols and Verifiable Markets**

> From state transitions to verifiable protocols.

Blockchain Engineering Atlas is an EVM-first, framework-free, bilingual curriculum for designing, building, verifying, and operating protocols that hold assets and enforce economic rules under public, replicated, and adversarial execution. It is not an investment guide, a token launch kit, or a collection of introductory Solidity tutorials.

The current repository is the complete **audit-first, skeleton-only** pass: architecture, visual identity, orientation, 18 branch indexes, Statecraft Protocol v0–v11 planning, source policy, translation overlays, static build, search, SEO, and validation. Atomic notes, smart contracts, deployments, and protocol implementations are intentionally not included yet.

## Architecture

```text
build.py                              static bilingual generator
content/en/blockchain/                canonical English Markdown
content/en/blockchain/<branch>/       one planning index per branch
content/es/blockchain/                sparse Spanish same-path overlays
static/                               CSS, search, favicon, PWA and OG assets
scripts/validate_site.py              generated-site gates
scripts/rasterize-brand-assets.sh     SVG to PNG branding helper
.github/workflows/deploy.yml          GitHub Pages build and deployment
site/                                 generated output; never hand-edit
```

English is canonical. Spanish is a sparse overlay; when a complete overlay is absent, the Spanish UI visibly serves the English source with an English canonical URL, `noindex, follow`, and no false Spanish `hreflang`.

## Build and validate

```sh
python3 -m py_compile build.py
python3 build.py
python3 scripts/validate_site.py
```

The generator uses the Python standard library as its baseline. CI pins Python-Markdown for richer rendering, but the built-in renderer preserves the architectural fallback.

Serve the generated output locally:

```sh
python3 -m http.server 8025 --directory site
```

Open `http://127.0.0.1:8025/en/` or `http://127.0.0.1:8025/es/`.

## Curriculum

The atlas contains seven numbered phases plus an always-active operations discipline:

1. Orientation.
2. Ledger and Execution.
3. Standards, Identity and Authority.
4. Correctness and Adversarial Engineering.
5. On-chain Markets and Finance.
6. Execution Markets and Scaling.
7. Proofs and Privacy.
8. dApp Clients, Indexing and Protocol Operations — active from v0.

The 18 branches plan 144 atomic notes. Their future runnable work converges in **Statecraft Protocol**, an educational, local/testnet-only protocol laboratory that grows from signed escrow to assets, smart accounts, governance, AMMs, vaults, lending, oracles, intents, L2/cross-chain messaging, zero knowledge, and operations.

## Version snapshot

The skeleton records a tooling snapshot consulted on **2026-07-18**:

- Solidity `0.8.36` — latest stable compiler release.
- Foundry `1.7.1` — stable tagged toolkit release; nightly builds are not the baseline.
- OpenZeppelin Contracts `5.6.1` — stable audited release; `5.7.0-rc.0` is not treated as stable.
- viem `2.55.2` — current stable release observed during the audit.
- Python-Markdown `3.10.2` — pinned only in the Pages workflow.

Future examples must pin their exact dependency and compiler versions again when implemented; this snapshot is not a promise of permanent currency.

## Safety boundary

> Educational implementation. Not audited. Not production-ready. Do not use with real funds.

No seed phrases, private keys, real-fund deployments, financial operations, investment advice, or production bridges belong in this repository. Test coverage is not an audit; passing invariants are evidence, not a proof of security, economic safety, operational safety, or decentralization.

Read [AGENTS.md](AGENTS.md), [CONTENT-PLAN.md](CONTENT-PLAN.md), [SOURCES.md](SOURCES.md), and [GLOSSARY.md](GLOSSARY.md) before changing taxonomy or content.
