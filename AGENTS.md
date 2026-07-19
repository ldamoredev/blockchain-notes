# AGENTS.md — Blockchain Engineering Atlas

Read this file completely, then `CONTENT-PLAN.md`, `SOURCES.md`, and `GLOSSARY.md` before changing content.

## Mission and current boundary

This repository is a framework-free bilingual atlas for blockchain protocol engineering. English Markdown is canonical; Spanish is a sparse same-path overlay with visible English fallback. The axis is EVM-first, not Ethereum-only, and Statecraft Protocol is the spine project.

The current pass is **audit-first, skeleton-only**. Until the user explicitly opens the atomic-content pass, do not add contracts, Foundry projects, deploy scripts, React apps, indexers, bots, local rollups, bridges, circuits, vulnerable contracts, mainnet integrations, or empty `examples/` directories. Describe future artifacts precisely without presenting them as implemented.

Never modify another Atlas repository.

## Repository contract

```text
content/en/blockchain/                   canonical pages
content/en/blockchain/<branch>/index.md  exactly one index for each of 18 branches
content/es/blockchain/                   same-path overlays; sparse is valid
static/                                  source assets copied by the build
scripts/                                 validation and branding helpers
build.py                                 generator and structural gates
site/                                    generated output; never hand-edit
examples/<branch>/<slug>/                future artifacts, not this pass
```

Taxonomy lives in `PHASES`, `BRANCHES`, `BRANCHES_ES`, `SPINE_BRANCHES`, and `SPINE_ROADMAP`. Keep 18 branches and Statecraft v0–v11 unless the user explicitly changes scope. Do not add Docusaurus, Astro, Next.js, VitePress, MkDocs, a CMS, a database, or a second generator.

## Required frontmatter

Every canonical page and every complete overlay requires:

```yaml
---
title: Exact title
description: Specific one-sentence description.
tags: [blockchain, specific-topic]
order: 0
updated: 2026-07-18
featured: false
draft: false
---
```

The first H1 must exactly match `title`. Use `draft: true` for incomplete work. At most one page may be featured. Keep Markdown compatible with the standard-library fallback renderer.

## Future note contract

Atomic notes normally contain, in order:

1. Mental model.
2. Why this matters.
3. Trust assumptions.
4. Mechanism.
5. State transitions.
6. Runnable artifact.
7. Tests or proof.
8. Invariants.
9. Threat model.
10. Known failure modes.
11. Operational concerns.
12. Pitfalls and limits.
13. `Connects to`.
14. Primary sources.

Future contract modules also require actors, privileges, emergency behavior, events, deterministic tests, fuzz tests, invariant tests, NatSpec, a reproducible deployment manifest, and the warning: **Educational / Not Audited / No Real Funds**.

## Links

Internal links use full-path wikilinks:

```text
[[blockchain/evm-execution-gas-and-storage/index|EVM Execution, Gas and Storage]]
```

Do not wikilink unimplemented candidate notes. Translate link labels, never targets. Cross-repository Atlas links and primary sources use full verified HTTPS URLs. Zero unresolved links is a hard gate.

## Accuracy and versions

- Never invent an EIP, API, network property, deployment address, testnet, wallet capability, opcode, or protocol guarantee.
- Distinguish `Final`, `Draft`, `Experimental`, and `Research` proposals.
- Do not call a proposal activated without checking the relevant network upgrade and official implementation documentation.
- Date and version unstable technologies; re-check before every practical note.
- Do not copy deployment addresses from secondary sources.
- Pin compiler, Foundry, libraries, analyzers, and client dependencies in future examples.
- Prefer specs, official docs, implementation repositories, papers, audits, and primary incident reports. Social posts and marketing pages are not authority.

The skeleton snapshot is Solidity 0.8.36, Foundry 1.7.1, OpenZeppelin Contracts 5.6.1 audited/stable, and viem 2.55.2, consulted 2026-07-18. Revalidate before implementation.

## Security and ethics

- Never use mainnet with real funds or recommend investment, trading, APY, token sales, or commercial NFT launches.
- Never request, generate, store, or commit real seed phrases or private keys.
- Vulnerable examples remain local-only and require an exploit test, impact statement, patch, regression test, and stated limit of the patch.
- Do not claim a contract is safe, audited, production-ready, decentralized, formally verified, or economically sound without evidence matching that exact claim.
- Do not equate coverage, unit tests, fuzzing, invariants, a library dependency, or a clean analyzer report with security.
- Expose owners, roles, guardians, upgradeability, admin keys, oracle operators, sequencers, bridge verification, frontends, RPCs, and indexers in every relevant trust model.
- Do not reinvent cryptography for production or deploy vulnerable code outside a local environment.
- RWAs and permissioned assets are technical studies, not legal advice.

## Tool and network policy

Use Anvil first, maintained public testnets only when needed, and local forks for deterministic investigation. As of the skeleton audit, Ethereum maintains Sepolia for application development and Hoodi for protocol/validator testing; Holesky is deprecated. Revalidate every network before use. BNB Chain is an EVM compatibility lab, not a separate taxonomy.

Tooling is Foundry-first: Forge, Cast, Anvil, and `solc`; OpenZeppelin supplies reviewed building blocks; TypeScript and viem are the main off-chain path. Hardhat may appear for comparison only. Free and open-source alternatives must exist for every required exercise.

## Bilingual and SEO rules

EN is canonical. A complete ES overlay has the same relative path, full frontmatter, and matching translated H1. If missing or stale, fallback must visibly declare English content, canonicalize to EN, use `noindex, follow`, preserve Spanish UI, and omit false ES `hreflang`. Never publish a partial translation as complete.

## Hard gates

Run:

```sh
python3 -m py_compile build.py
python3 build.py
python3 scripts/validate_site.py
```

Completion requires zero taxonomy errors, zero unresolved links, exactly 18 branch indexes, 144 candidate notes, zero atomic notes, correct EN/ES fallback metadata, valid search indexes and sitemap, present branding assets, working internal links and fragments, no wrong topic slugs, no residual branding copied from another Atlas, no obvious console errors, and reasonable desktop/mobile rendering. Do not weaken gates to make a change pass.

## Git and scope

Preserve user work. Do not commit, push, deploy, install dependencies, or change another repository unless explicitly requested. Never hand-edit `site/`.
