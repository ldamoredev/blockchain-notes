#!/usr/bin/env python3
"""Build Blockchain Engineering Atlas as a static bilingual knowledge site.

The canonical notes live in content/en/. Translated overlays live in
content/<locale>/ with the same relative paths. The generated site is written
to site/<locale>/ plus a small language landing page at site/index.html.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT_ROOT = ROOT / "content"
CANONICAL_CONTENT = CONTENT_ROOT / "en"
STATIC = ROOT / "static"
OUT = ROOT / "site"

SECTION = "blockchain"
LOCALES = ("en", "es")
DEFAULT_LOCALE = "en"
CURRENT_LOCALE = DEFAULT_LOCALE

SITE_NAME = "Blockchain Engineering Atlas"
SITE_SHORT_NAME = "Blockchain Atlas"
SITE_AUTHOR = "Lautaro Damore"
SITE_URL = os.environ.get("SITE_URL", "https://ldamoredev.github.io/blockchain-notes").rstrip("/")
GITHUB_URL = os.environ.get("GITHUB_URL", "https://github.com/ldamoredev/blockchain-notes")
THEME_COLOR = "#D8A84E"

# Published sibling URLs were verified during the skeleton audit. Cross-repository
# references always use full external URLs; wikilinks remain inside this atlas.
RELATED_ATLASES = (
    {
        "key": "atlas-i",
        "site": "https://ldamoredev.github.io/lowlevel-notes",
        "github": "https://github.com/ldamoredev/lowlevel-notes",
        "accent": "copper",
        "en": {"title": "Low-Level Atlas I", "summary": "Machine model, C, memory, assembly, toolchains, systems, concurrency, and an operating system from scratch."},
        "es": {"title": "Low-Level Atlas I", "summary": "Modelo de máquina, C, memoria, assembly, toolchains, sistemas, concurrencia y un sistema operativo desde cero."},
    },
    {
        "key": "atlas-ii",
        "site": "https://ldamoredev.github.io/lowlevel-notes-ii",
        "github": "https://github.com/ldamoredev/lowlevel-notes-ii",
        "accent": "blueprint",
        "en": {"title": "Low-Level Atlas II", "summary": "Applied systems built from scratch: shell, allocator, regex engine, Git, HTTP server, and database engine."},
        "es": {"title": "Low-Level Atlas II", "summary": "Sistemas aplicados desde cero: shell, allocator, motor regex, Git, servidor HTTP y motor de base de datos."},
    },
    {
        "key": "atlas-iii",
        "site": "https://ldamoredev.github.io/lowlevel-notes-iii",
        "github": "https://github.com/ldamoredev/lowlevel-notes-iii",
        "accent": "signal",
        "en": {"title": "Low-Level Atlas III", "summary": "Sockets, protocols, WebSocket, concurrency at scale, messaging architecture, and a real-time chat."},
        "es": {"title": "Low-Level Atlas III", "summary": "Sockets, protocolos, WebSocket, concurrencia a escala, arquitectura de mensajería y un chat en tiempo real."},
    },
    {
        "key": "ai-atlas",
        "site": "https://ldamoredev.github.io/ai-notes",
        "github": "https://github.com/ldamoredev/ai-notes",
        "accent": "ai",
        "en": {"title": "AI Atlas", "summary": "Models, RAG, agents, evaluation, safety, MLOps, product engineering, and inference optimization."},
        "es": {"title": "AI Atlas", "summary": "Modelos, RAG, agentes, evaluación, seguridad, MLOps, producto y optimización de inferencia."},
    },
    {
        "key": "wasm-ai",
        "site": "https://ldamoredev.github.io/wasm-ai-notes",
        "github": "https://github.com/ldamoredev/wasm-ai-notes",
        "accent": "wasm",
        "en": {"title": "WebAssembly AI Atlas", "summary": "Portable execution, browser inference, hardware acceleration, local-first AI, WASI components, and verified outputs."},
        "es": {"title": "WebAssembly AI Atlas", "summary": "Ejecución portable, inferencia en browser, aceleración, AI local-first, componentes WASI y outputs verificables."},
    },
)

SITE_DESCRIPTION = (
    "An EVM-first technical atlas for designing, building, verifying, and operating "
    "blockchain protocols that hold assets and enforce economic rules under public, "
    "replicated, and adversarial execution."
)
SITE_DESCRIPTION_ES = (
    "Un atlas técnico EVM-first para diseñar, construir, verificar y operar protocolos "
    "blockchain que mantienen activos y reglas económicas bajo ejecución pública, "
    "replicada y adversarial."
)
SITE_KEYWORDS = [
    "blockchain engineering", "Ethereum", "EVM", "Solidity", "Foundry",
    "smart contract security", "DeFi", "account abstraction", "MEV",
    "rollups", "cross-chain", "zero knowledge", "protocol operations",
]

OG_LOCALE = {"en": "en_US", "es": "es_ES"}
LOCALE_LABEL = {"en": "EN", "es": "ES"}
LOCALE_NAME = {"en": "English", "es": "Español"}

PHASES = (
    {"key": "Orientation", "num": "00", "href": "blockchain/phase-00-orientation.html", "icon": "compass"},
    {"key": "Ledger-Execution", "num": "01", "href": "blockchain/phase-01-ledger-and-execution.html", "icon": "block"},
    {"key": "Identity-Authority", "num": "02", "href": "blockchain/phase-02-standards-identity-and-authority.html", "icon": "signature"},
    {"key": "Adversarial", "num": "03", "href": "blockchain/phase-03-correctness-and-adversarial-engineering.html", "icon": "shield"},
    {"key": "Markets", "num": "04", "href": "blockchain/phase-04-on-chain-markets-and-finance.html", "icon": "amm"},
    {"key": "Scaling", "num": "05", "href": "blockchain/phase-05-execution-markets-and-scaling.html", "icon": "rollup"},
    {"key": "Proofs", "num": "06", "href": "blockchain/phase-06-proofs-and-privacy.html", "icon": "proof"},
    {"key": "Always-on", "num": "★", "href": "blockchain/phase-always-on.html", "icon": "monitor"},
)
PHASE_KEYS = tuple(p["key"] for p in PHASES)

# Cards shown in the Orientation phase section on the home page. Orientation has
# no branches, so it surfaces the entry-layer notes instead of a branch grid.
# (root slug, icon, accent)
ORIENTATION_ENTRY_CARDS = (
    ("start-here", "compass", "emerald"),
    ("must-know", "spark", "emerald"),
    ("index", "nodes", "slate"),
)

BRANCHES = {
    "blockchain-state-consensus-and-finality": {"label": "Blockchain State, Consensus & Finality", "group": "Ledger-Execution", "summary": "Replicated state machines, blocks, roots, consensus, fork choice, finality, data availability, reorgs, censorship, safety, and liveness.", "accent": "gold", "icon": "block", "planned_notes": 8},
    "evm-execution-gas-and-storage": {"label": "EVM Execution, Gas & Storage", "group": "Ledger-Execution", "summary": "Bytecode, call frames, ABI, calldata, memory, persistent and transient storage, logs, reverts, opcodes, precompiles, and gas.", "accent": "execution", "icon": "evm", "planned_notes": 8},
    "solidity-and-contract-architecture": {"label": "Solidity & Contract Architecture", "group": "Ledger-Execution", "summary": "Modern Solidity, state machines, composition, interfaces, libraries, deployment patterns, storage layout, and explicit module boundaries.", "accent": "state", "icon": "braces", "planned_notes": 8},
    "tokens-signatures-and-contract-standards": {"label": "Tokens, Signatures & Contract Standards", "group": "Identity-Authority", "summary": "ERC interfaces, approvals, permits, typed signatures, contract signatures, Merkle claims, replay protection, and hostile token behavior.", "accent": "proof", "icon": "signature", "planned_notes": 8},
    "smart-accounts-and-wallet-ux": {"label": "Smart Accounts & Wallet UX", "group": "Identity-Authority", "summary": "EOAs, contract wallets, ERC-4337, EIP-7702, session keys, passkeys, sponsorship, recovery, permissions, and delegation risk.", "accent": "execution", "icon": "wallet", "planned_notes": 8},
    "access-control-upgrades-and-governance": {"label": "Access Control, Upgrades & Governance", "group": "Identity-Authority", "summary": "Roles, multisigs, timelocks, guardians, emergency powers, proxies, immutable alternatives, governance capture, and admin-key risk.", "accent": "gold", "icon": "governance", "planned_notes": 8},
    "testing-fuzzing-and-formal-methods": {"label": "Testing, Fuzzing & Formal Methods", "group": "Adversarial", "summary": "Unit, fuzz, stateful, invariant, fork, differential, symbolic, SMT, model-based, gas, and failure-injection testing.", "accent": "verified", "icon": "shield", "planned_notes": 8},
    "smart-contract-security-and-exploit-labs": {"label": "Smart Contract Security & Exploit Labs", "group": "Adversarial", "summary": "Technical and economic exploits, vulnerable assumptions, exploit tests, patches, regression tests, incident containment, and limits of fixes.", "accent": "risk", "icon": "shield", "planned_notes": 8},
    "automated-market-makers-and-liquidity": {"label": "Automated Market Makers & Liquidity", "group": "Markets", "summary": "Constant-product pools, LP shares, fees, slippage, arbitrage, TWAP, concentrated liquidity, routing, hooks, and manipulation.", "accent": "state", "icon": "amm", "planned_notes": 8},
    "lending-collateral-and-liquidations": {"label": "Lending, Collateral & Liquidations", "group": "Markets", "summary": "Index accounting, utilization, LTV, health factors, liquidation incentives, insolvency, reserves, correlated risk, and bad debt.", "accent": "warning", "icon": "lending", "planned_notes": 8},
    "vaults-yield-and-tokenized-positions": {"label": "Vaults, Yield & Tokenized Positions", "group": "Markets", "summary": "ERC-4626 shares and assets, rounding, fees, donation attacks, strategy adapters, profit and loss, queues, and emergency exits.", "accent": "proof", "icon": "vault", "planned_notes": 8},
    "oracles-automation-and-randomness": {"label": "Oracles, Automation & Randomness", "group": "Markets", "summary": "External data, TWAPs, staleness, heartbeats, normalization, circuit breakers, fallback feeds, keepers, and verifiable randomness.", "accent": "gold", "icon": "oracle", "planned_notes": 8},
    "stablecoins-rwas-and-permissioned-assets": {"label": "Stablecoins, RWAs & Permissioned Assets", "group": "Markets", "summary": "Peg mechanisms, reserves, redemption, transfer controls, identity claims, tokenized real-world assets, custody, and legal/technical boundaries.", "accent": "slate", "icon": "scale", "planned_notes": 8},
    "mev-mempools-intents-and-auctions": {"label": "MEV, Mempools, Intents & Auctions", "group": "Scaling", "summary": "Transaction ordering, builders, searchers, private order flow, batch auctions, solvers, partial fills, surplus, censorship, and MEV-aware design.", "accent": "risk", "icon": "auction", "planned_notes": 8},
    "rollups-data-availability-and-l2": {"label": "Rollups, Data Availability & L2", "group": "Scaling", "summary": "Optimistic and validity rollups, sequencers, proofs, blobs, forced inclusion, settlement, withdrawals, upgrade keys, and escape hatches.", "accent": "execution", "icon": "rollup", "planned_notes": 8},
    "cross-chain-messaging-and-bridges": {"label": "Cross-Chain Messaging & Bridges", "group": "Scaling", "summary": "Canonical and external bridges, message verification, replay protection, idempotency, finality mismatch, rate limits, wrapped assets, and recovery.", "accent": "proof", "icon": "bridge", "planned_notes": 8},
    "zero-knowledge-privacy-and-verifiable-compute": {"label": "Zero Knowledge, Privacy & Verifiable Compute", "group": "Proofs", "summary": "Commitments, circuits, witnesses, public inputs, SNARKs, STARKs, nullifiers, Solidity verifiers, privacy limits, and under-constraint risk.", "accent": "proof", "icon": "proof", "planned_notes": 8},
    "dapp-clients-indexing-and-protocol-operations": {"label": "dApp Clients, Indexing & Protocol Operations", "group": "Always-on", "summary": "Typed clients, RPC, transaction lifecycle, reorg-safe indexing, reconciliation, monitoring, roles, alerts, incident response, and runbooks.", "accent": "verified", "icon": "monitor", "planned_notes": 8},
}

BRANCHES_ES = {
    "blockchain-state-consensus-and-finality": {"label": "Estado Blockchain, Consenso y Finalidad", "summary": "Máquinas de estado replicadas, bloques, roots, consenso, fork choice, finalidad, disponibilidad de datos, reorgs, censura, safety y liveness."},
    "evm-execution-gas-and-storage": {"label": "Ejecución EVM, Gas y Storage", "summary": "Bytecode, call frames, ABI, calldata, memory, storage persistente y transitorio, logs, reverts, opcodes, precompiles y gas."},
    "solidity-and-contract-architecture": {"label": "Solidity y Arquitectura de Contratos", "summary": "Solidity moderno, máquinas de estado, composición, interfaces, libraries, deployments, storage layout y límites explícitos entre módulos."},
    "tokens-signatures-and-contract-standards": {"label": "Tokens, Firmas y Estándares de Contratos", "summary": "Interfaces ERC, approvals, permits, firmas tipadas y de contratos, Merkle claims, replay protection y tokens hostiles."},
    "smart-accounts-and-wallet-ux": {"label": "Smart Accounts y UX de Wallets", "summary": "EOAs, contract wallets, ERC-4337, EIP-7702, session keys, passkeys, sponsorship, recovery, permisos y riesgo de delegación."},
    "access-control-upgrades-and-governance": {"label": "Control de Acceso, Upgrades y Gobernanza", "summary": "Roles, multisigs, timelocks, guardians, poderes de emergencia, proxies, alternativas inmutables, captura y riesgo de admin keys."},
    "testing-fuzzing-and-formal-methods": {"label": "Testing, Fuzzing y Métodos Formales", "summary": "Tests unitarios, fuzz, stateful, invariantes, forks, differential, symbolic, SMT, model-based, gas y failure injection."},
    "smart-contract-security-and-exploit-labs": {"label": "Seguridad de Smart Contracts y Exploit Labs", "summary": "Exploits técnicos y económicos, suposiciones vulnerables, tests de explotación, patches, regresiones, contención y límites del fix."},
    "automated-market-makers-and-liquidity": {"label": "Automated Market Makers y Liquidez", "summary": "Pools constant-product, LP shares, fees, slippage, arbitraje, TWAP, liquidez concentrada, routing, hooks y manipulación."},
    "lending-collateral-and-liquidations": {"label": "Lending, Colateral y Liquidaciones", "summary": "Accounting por índices, utilización, LTV, health factors, incentivos, insolvencia, reserves, riesgo correlacionado y bad debt."},
    "vaults-yield-and-tokenized-positions": {"label": "Vaults, Yield y Posiciones Tokenizadas", "summary": "Shares y assets ERC-4626, rounding, fees, donation attacks, adapters, ganancias y pérdidas, queues y salidas de emergencia."},
    "oracles-automation-and-randomness": {"label": "Oráculos, Automatización y Randomness", "summary": "Datos externos, TWAPs, staleness, heartbeats, normalización, circuit breakers, feeds de fallback, keepers y randomness verificable."},
    "stablecoins-rwas-and-permissioned-assets": {"label": "Stablecoins, RWAs y Activos Permissioned", "summary": "Pegs, reservas, redemption, controles de transferencia, identity claims, RWAs tokenizados, custody y límites legales/técnicos."},
    "mev-mempools-intents-and-auctions": {"label": "MEV, Mempools, Intents y Subastas", "summary": "Orden de transacciones, builders, searchers, order flow privado, batch auctions, solvers, partial fills, surplus, censura y diseño MEV-aware."},
    "rollups-data-availability-and-l2": {"label": "Rollups, Data Availability y L2", "summary": "Rollups optimistas y de validez, sequencers, proofs, blobs, forced inclusion, settlement, retiros, upgrade keys y escape hatches."},
    "cross-chain-messaging-and-bridges": {"label": "Mensajería Cross-Chain y Bridges", "summary": "Bridges canónicos y externos, verificación, replay protection, idempotencia, mismatch de finalidad, rate limits, activos wrapped y recovery."},
    "zero-knowledge-privacy-and-verifiable-compute": {"label": "Zero Knowledge, Privacidad y Cómputo Verificable", "summary": "Commitments, circuits, witnesses, public inputs, SNARKs, STARKs, nullifiers, Solidity verifiers, límites de privacidad y under-constraints."},
    "dapp-clients-indexing-and-protocol-operations": {"label": "Clientes dApp, Indexación y Operaciones", "summary": "Clientes tipados, RPC, lifecycle de transacciones, indexación reorg-safe, reconciliación, monitoreo, roles, alertas, incident response y runbooks."},
}

GROUP_LABELS = {
    "en": {"Orientation": "Orientation", "Ledger-Execution": "Ledger and Execution", "Identity-Authority": "Standards, Identity and Authority", "Adversarial": "Correctness and Adversarial Engineering", "Markets": "On-chain Markets and Finance", "Scaling": "Execution Markets and Scaling", "Proofs": "Proofs and Privacy", "Always-on": "Always Active"},
    "es": {"Orientation": "Orientación", "Ledger-Execution": "Ledger y Ejecución", "Identity-Authority": "Estándares, Identidad y Autoridad", "Adversarial": "Correctness e Ingeniería Adversarial", "Markets": "Mercados y Finanzas On-chain", "Scaling": "Mercados de Ejecución y Escalado", "Proofs": "Pruebas y Privacidad", "Always-on": "Siempre Activo"},
}

# v0 → v11 roadmap for Statecraft Protocol. Every milestone is planned in this pass;
# implementation belongs to future atomic notes and examples.
SPINE_BRANCHES = tuple(BRANCHES)
SPINE_ROADMAP = (
    {"version":"v0","icon":"signature","branches":("solidity-and-contract-architecture","tokens-signatures-and-contract-standards","testing-fuzzing-and-formal-methods","dapp-clients-indexing-and-protocol-operations"),"en":{"title":"State, signatures and escrow","modules":"Escrow · timeouts · pull payments · EIP-712","invariant":"A signed order executes at most once.","threat":"Replay, reentrancy, stuck funds, timestamp boundaries.","artifact":"Signed Escrow and Commit-Reveal Auction specifications."},"es":{"title":"Estado, firmas y escrow","modules":"Escrow · timeouts · pull payments · EIP-712","invariant":"Una orden firmada se ejecuta como máximo una vez.","threat":"Replay, reentrancy, fondos trabados y límites temporales.","artifact":"Especificaciones de Signed Escrow y Commit-Reveal Auction."}},
    {"version":"v1","icon":"file","branches":("tokens-signatures-and-contract-standards",),"en":{"title":"Asset layer","modules":"ERC-20 · permit · vesting · Merkle claims · membership","invariant":"Accounted assets equal valid minted and transferred supply.","threat":"Non-standard tokens, fee-on-transfer, rebasing, allowance races.","artifact":"Merkle Distributor and safe asset adapter."},"es":{"title":"Capa de activos","modules":"ERC-20 · permit · vesting · Merkle claims · membership","invariant":"Los activos contabilizados coinciden con supply y transferencias válidas.","threat":"Tokens no estándar, fee-on-transfer, rebasing y allowance races.","artifact":"Merkle Distributor y adaptador seguro de activos."}},
    {"version":"v2","icon":"wallet","branches":("smart-accounts-and-wallet-ux","tokens-signatures-and-contract-standards"),"en":{"title":"Programmable account","modules":"Batch calls · EIP-1271 · session keys · limits · recovery","invariant":"Delegated authority never exceeds its explicit scope.","threat":"Module escalation, nonce confusion, malicious sponsorship, recovery capture.","artifact":"Modular Smart Account with a reproducible local flow."},"es":{"title":"Cuenta programable","modules":"Batch calls · EIP-1271 · session keys · límites · recovery","invariant":"La autoridad delegada nunca excede su alcance explícito.","threat":"Escalada de módulos, nonces, sponsorship malicioso y captura de recovery.","artifact":"Modular Smart Account con flujo local reproducible."}},
    {"version":"v3","icon":"governance","branches":("access-control-upgrades-and-governance",),"en":{"title":"Authority and governance","modules":"Roles · multisig · timelock · guardian · upgrades","invariant":"No governed action executes before its delay and authorization.","threat":"Admin compromise, storage collision, governance capture, unsafe pause.","artifact":"Governed Treasury and immutable comparison."},"es":{"title":"Autoridad y gobernanza","modules":"Roles · multisig · timelock · guardian · upgrades","invariant":"Ninguna acción gobernada se ejecuta antes de su delay y autorización.","threat":"Compromiso admin, storage collision, captura y pausas inseguras.","artifact":"Governed Treasury y comparación inmutable."}},
    {"version":"v4","icon":"amm","branches":("automated-market-makers-and-liquidity","oracles-automation-and-randomness"),"en":{"title":"Automated market maker","modules":"Pool · LP shares · swaps · fees · TWAP","invariant":"Adjusted reserves preserve the constant-product bound.","threat":"Price manipulation, sandwiching, callback abuse, rounding leakage.","artifact":"Constant-Product AMM with manipulation lab."},"es":{"title":"Automated market maker","modules":"Pool · LP shares · swaps · fees · TWAP","invariant":"Las reservas ajustadas preservan el límite constant-product.","threat":"Manipulación, sandwiching, callbacks y pérdidas por rounding.","artifact":"Constant-Product AMM con laboratorio de manipulación."}},
    {"version":"v5","icon":"vault","branches":("vaults-yield-and-tokenized-positions","testing-fuzzing-and-formal-methods"),"en":{"title":"Tokenized vault","modules":"Shares · previews · fees · strategy · emergency exit","invariant":"Every redeemable share maps to accounted assets under stated rounding.","threat":"Donation and inflation attacks, loss concealment, queue insolvency.","artifact":"ERC-4626 Vault with a simulated strategy."},"es":{"title":"Vault tokenizado","modules":"Shares · previews · fees · strategy · emergency exit","invariant":"Cada share redimible corresponde a assets contabilizados según el rounding.","threat":"Donation/inflation attacks, pérdidas ocultas e insolvencia de queues.","artifact":"ERC-4626 Vault con estrategia simulada."}},
    {"version":"v6","icon":"lending","branches":("lending-collateral-and-liquidations","oracles-automation-and-randomness","vaults-yield-and-tokenized-positions"),"en":{"title":"Lending and liquidations","modules":"Collateral · debt indexes · health · liquidations · bad debt","invariant":"Assets held cover accounted liabilities until an explicit insolvency state.","threat":"Oracle manipulation, stale interest, bad debt, liquidation races.","artifact":"Collateralized Lending Market and local liquidator."},"es":{"title":"Lending y liquidaciones","modules":"Colateral · debt indexes · health · liquidaciones · bad debt","invariant":"Los assets cubren liabilities hasta un estado explícito de insolvencia.","threat":"Manipulación de oráculos, interés stale, bad debt y carreras.","artifact":"Collateralized Lending Market y liquidator local."}},
    {"version":"v7","icon":"oracle","branches":("oracles-automation-and-randomness","dapp-clients-indexing-and-protocol-operations"),"en":{"title":"Oracle and automation layer","modules":"Feeds · staleness · deviations · circuit breakers · keepers","invariant":"Unsafe or unavailable prices fail closed and visibly.","threat":"Stale data, decimals, sequencer downtime, fallback correlation.","artifact":"Oracle failure simulator and Verifiable Random Raffle."},"es":{"title":"Capa de oráculos y automatización","modules":"Feeds · staleness · deviations · circuit breakers · keepers","invariant":"Precios inseguros o ausentes fallan de forma cerrada y visible.","threat":"Datos stale, decimals, downtime del sequencer y fallbacks correlacionados.","artifact":"Simulador de fallas y Verifiable Random Raffle."}},
    {"version":"v8","icon":"auction","branches":("mev-mempools-intents-and-auctions","tokens-signatures-and-contract-standards"),"en":{"title":"Intent and auction execution","modules":"Signed intents · partial fills · solvers · batch settlement","invariant":"Fills respect authorization, remaining quantity, expiry, and slippage.","threat":"Frontrunning, solver censorship, replay, surplus theft.","artifact":"Batch Intent Auction with ordering simulation."},"es":{"title":"Ejecución por intents y subastas","modules":"Signed intents · partial fills · solvers · batch settlement","invariant":"Los fills respetan autorización, cantidad, expiración y slippage.","threat":"Frontrunning, censura de solvers, replay y robo de surplus.","artifact":"Batch Intent Auction con simulación de ordering."}},
    {"version":"v9","icon":"bridge","branches":("rollups-data-availability-and-l2","cross-chain-messaging-and-bridges"),"en":{"title":"L2 and cross-chain protocol","modules":"L1/L2 settlement · messages · per-chain accounting · recovery","invariant":"Each valid message changes destination state at most once.","threat":"Finality mismatch, replay, bridge governance, partial failure.","artifact":"Cross-Chain State Mirror in a reproducible multi-chain lab."},"es":{"title":"Protocolo L2 y cross-chain","modules":"Settlement L1/L2 · mensajes · accounting por chain · recovery","invariant":"Cada mensaje válido cambia el destino como máximo una vez.","threat":"Mismatch de finalidad, replay, gobernanza del bridge y fallas parciales.","artifact":"Cross-Chain State Mirror en laboratorio multi-chain."}},
    {"version":"v10","icon":"proof","branches":("zero-knowledge-privacy-and-verifiable-compute","tokens-signatures-and-contract-standards"),"en":{"title":"Zero-knowledge extension","modules":"Circuit · membership proof · nullifier · Solidity verifier","invariant":"A valid credential proves eligibility without reusable disclosure.","threat":"Under-constrained circuits, replay, toxic setup, metadata leakage.","artifact":"ZK Eligibility Registry with invalid-witness tests."},"es":{"title":"Extensión zero-knowledge","modules":"Circuit · membership proof · nullifier · Solidity verifier","invariant":"Una credencial válida prueba elegibilidad sin disclosure reutilizable.","threat":"Circuitos under-constrained, replay, setup tóxico y metadata leakage.","artifact":"ZK Eligibility Registry con tests de witnesses inválidos."}},
    {"version":"v11","icon":"monitor","branches":("dapp-clients-indexing-and-protocol-operations","testing-fuzzing-and-formal-methods"),"en":{"title":"Production operations","modules":"Indexer · monitors · manifests · alerts · runbooks · drills","invariant":"Derived operational state reconciles with canonical on-chain events.","threat":"RPC disagreement, missed reorgs, stale alerts, privileged drift.","artifact":"Protocol Operations Console and incident simulation."},"es":{"title":"Operaciones de producción","modules":"Indexer · monitors · manifests · alertas · runbooks · drills","invariant":"El estado operacional derivado reconcilia con eventos on-chain canónicos.","threat":"Desacuerdo RPC, reorgs omitidos, alertas stale y drift de privilegios.","artifact":"Protocol Operations Console y simulación de incidentes."}},
)

UI_STRINGS = {
    "en": {
        "brand_sub": "State & Settlement",
        "theme_toggle": "Toggle theme",
        "light_mode": "Light",
        "dark_mode": "Dark",
        "atlas_home": "Atlas Home",
        "entry_layer": "Entry Layer",
        "ai_index": "Blockchain Index",
        "learning_path": "Learning Path",
        "reference_system": "Reference System",
        "registries": "Registries",
        "overview": "Overview",
        "updated_short": "skeleton",
        "nav_toggle": "Toggle navigation",
        "skip_to_content": "Skip to content",
        "search_placeholder": "Search branches, phases, sources...",
        "bc_home": "Home",
        "bc_ai": "Blockchain",
        "min_read": "min read",
        "reading_time_title": "Estimated reading time",
        "updated": "Updated",
        "last_updated_title": "Last updated",
        "on_this_page": "On This Page",
        "on_this_page_aria": "On this page",
        "back_to_top": "Back to top",
        "previous": "Previous",
        "next": "Next",
        "related_notes": "Related notes",
        "lang_switch_aria": "Language",
        "translation_pending": "Translation pending: this page keeps the English canonical source while the Spanish navigation remains available.",
        "home_title": "Blockchain Engineering Atlas",
        "home_subtitle": "From state transitions to verifiable protocols.",
        "home_lede": "An EVM-first atlas for protocols that modify shared state and assets under public, replicated, and adversarial execution — from ledger and bytecode to markets, proofs, settlement, and operations.",
        "scheme_aria": "Transaction to final settlement state transition",
        "scheme_signed": "signed calldata",
        "scheme_meta": "nonce · value · gas",
        "scheme_execution": "deterministic execution",
        "scheme_trace": "call trace",
        "scheme_frame": "stack · memory · storage",
        "scheme_checkpoint": "state root checkpoint",
        "scheme_finality": "block · root · finality",
        "scheme_progress": "included → safe → finalized",
        "scheme_local": "LOCAL ONLY",
        "safety_notice": "Educational implementation. Not audited. Not production-ready. Do not use with real funds.",
        "home_explore": "Start the atlas",
        "home_playbooks": "Open Statecraft roadmap",
        "stat_pages": "Canonical pages",
        "stat_branches": "Branches",
        "stat_milestones": "Statecraft milestones",
        "stat_atomic": "Atomic notes implemented",
        "path_eyebrow": "Build order",
        "path_h2": "Follow every state change to settlement.",
        "path_p": "Start with replicated state and finality, trace EVM execution and storage, design contracts and signatures, prove invariants, then compose markets, L2 settlement, cross-chain messages, zero-knowledge proofs, and operations.",
        "prereq_label": "Prerequisites",
        "prereq_copy": "Production software experience, TypeScript, basic distributed-systems and cryptography vocabulary, and willingness to reason about adversarial behavior. EVM internals and protocol economics are introduced progressively.",
        "path_cta": "Open Start Here",
        "phase_label": "Phase",
        "phase_overview": "Phase page",
        "branch_singular": "branch",
        "branch_plural": "branches",
        "note_singular": "atomic note",
        "note_plural": "atomic notes",
        "branch_explore": "Open branch",
        "branch_notes_suffix": "planned notes",
        "branch_status": "skeleton ready",
        "featured_label": "Featured note",
        "ref_eyebrow": "Reference layer",
        "ref_h2": "Specifications before abstractions",
        "ref_p": "The standards, networks, and tooling registries keep status, versions, trust assumptions, and change-sensitive facts explicit and reviewable.",
        "footer_about": "A framework-free bilingual atlas for state, deterministic execution, verifiable markets, security, and protocol operations.",
        "footer_start": "Start Here",
        "footer_index": "Full index",
        "landing_title": "Choose your language",
        "landing_sub": "Blockchain Engineering Atlas",
        "title_index": "Blockchain Engineering Atlas Index",
        "title_notes": "Pages",
        "tag_Orientation": "Calibrate the map",
        "tag_Ledger-Execution": "Make state transitions explicit",
        "tag_Identity-Authority": "Program assets and authority",
        "tag_Adversarial": "Prove properties under attack",
        "tag_Markets": "Compose economic state machines",
        "tag_Scaling": "Separate execution from settlement",
        "tag_Proofs": "Verify without revealing everything",
        "tag_Always-on": "Measure and verify",
        "intent_Orientation": "Prerequisites, trust vocabulary, local/testnet-only policy, registries, and linear versus Statecraft-led reading paths.",
        "intent_Ledger-Execution": "Model replicated state, finality, EVM execution, gas, storage, and modular Solidity before composing financial behavior.",
        "intent_Identity-Authority": "Treat tokens, signatures, smart accounts, roles, upgrades, and governance as explicit authority systems.",
        "intent_Adversarial": "Specify properties, fuzz state transitions, reproduce exploits, patch assumptions, and keep regression evidence.",
        "intent_Markets": "Build accounting-first AMMs, lending, vaults, oracles, stable assets, and liquidation mechanisms with economic invariants.",
        "intent_Scaling": "Study ordering markets, rollups, data availability, settlement, and cross-chain failure as one execution pipeline.",
        "intent_Proofs": "Build small auditable circuits and on-chain verifiers while exposing setup, privacy, replay, and constraint assumptions.",
        "intent_Always-on": "Operate typed clients, reorg-safe indexers, monitors, manifests, alerts, runbooks, and invariant reports from v0.",
        "continuity_eyebrow": "Independent protocol-engineering atlas",
        "continuity_h2": "Shared state under adversarial execution.",
        "continuity_p": "Low-Level Atlas explains the machine; AI Atlas explains intelligent systems; WebAssembly AI Atlas connects portable execution and AI. This atlas owns protocol state, authority, markets, proofs, settlement, and operations.",
        "continuity_open": "Open atlas",
        "continuity_repo": "Repository",
        "spine_eyebrow": "Spine project",
        "spine_h2": "Statecraft Protocol · v0 → v11",
        "spine_p": "A local/testnet-only protocol laboratory that grows from signed escrow into assets, accounts, governance, markets, lending, L2 messaging, proofs, and production operations. Every trust boundary stays visible.",
        "spine_cta": "Open Statecraft roadmap",
        "roadmap_layer": "Modules",
        "roadmap_branches": "Branches",
        "roadmap_output": "Artifact",
        "roadmap_status": "Planned",
        "platform_eyebrow": "Technology map",
        "platform_h2": "Different layers, different guarantees.",
        "platform_p": "Execution, settlement, external data, derived state, and proofs solve different problems and carry different trust assumptions.",
        "platform_environment": "Component",
        "platform_role": "Engineering role",
        "stability_eyebrow": "Security status",
        "stability_h2": "Correctness is not the same as safety.",
        "stability_p": "Every artifact distinguishes implementation, test evidence, invariant evidence, exploit history, patch status, audit status, and deployment environment.",
        "status_stable": "INVARIANT-TESTED",
        "status_conditional": "PRIVILEGED",
        "status_experimental": "EXPERIMENTAL",
        "status_fallback": "LOCAL / TESTNET ONLY",
    },
    "es": {
        "brand_sub": "Estado y Settlement",
        "theme_toggle": "Cambiar tema",
        "light_mode": "Claro",
        "dark_mode": "Oscuro",
        "atlas_home": "Inicio del Atlas",
        "entry_layer": "Capa de entrada",
        "ai_index": "Índice Blockchain",
        "learning_path": "Ruta de aprendizaje",
        "reference_system": "Sistema de referencia",
        "registries": "Registros",
        "overview": "Resumen",
        "updated_short": "skeleton",
        "nav_toggle": "Alternar navegación",
        "skip_to_content": "Saltar al contenido",
        "search_placeholder": "Buscar ramas, fases, fuentes...",
        "bc_home": "Inicio",
        "bc_ai": "Blockchain",
        "min_read": "min de lectura",
        "reading_time_title": "Tiempo estimado de lectura",
        "updated": "Actualizado",
        "last_updated_title": "Última actualización",
        "on_this_page": "En esta página",
        "on_this_page_aria": "En esta página",
        "back_to_top": "Volver arriba",
        "previous": "Anterior",
        "next": "Siguiente",
        "related_notes": "Notas relacionadas",
        "lang_switch_aria": "Idioma",
        "translation_pending": "Traducción pendiente: esta página conserva la fuente canónica en inglés mientras la navegación sigue disponible en español.",
        "home_title": "Atlas de Ingeniería Blockchain",
        "home_subtitle": "De transiciones de estado a protocolos verificables.",
        "home_lede": "Un atlas EVM-first para protocolos que modifican estado compartido y activos bajo ejecución pública, replicada y adversarial: del ledger y el bytecode a mercados, pruebas, settlement y operaciones.",
        "scheme_aria": "Transición desde una transacción hasta el estado final de settlement",
        "scheme_signed": "calldata firmada",
        "scheme_meta": "nonce · valor · gas",
        "scheme_execution": "ejecución determinística",
        "scheme_trace": "traza de llamadas",
        "scheme_frame": "stack · memory · storage",
        "scheme_checkpoint": "checkpoint del state root",
        "scheme_finality": "bloque · root · finalidad",
        "scheme_progress": "incluida → safe → finalizada",
        "scheme_local": "SOLO LOCAL",
        "safety_notice": "Implementación educativa. No auditada. No está lista para producción. No usar con fondos reales.",
        "home_explore": "Empezar el atlas",
        "home_playbooks": "Abrir roadmap de Statecraft",
        "stat_pages": "Páginas canónicas",
        "stat_branches": "Ramas",
        "stat_milestones": "Hitos de Statecraft",
        "stat_atomic": "Notas atómicas implementadas",
        "path_eyebrow": "Orden de construcción",
        "path_h2": "Seguí cada cambio de estado hasta settlement.",
        "path_p": "Empezá con estado replicado y finalidad, trazá ejecución EVM y storage, diseñá contratos y firmas, probá invariantes y después componé mercados, settlement L2, mensajes cross-chain, pruebas zero-knowledge y operaciones.",
        "prereq_label": "Prerrequisitos",
        "prereq_copy": "Experiencia con software de producción, TypeScript, vocabulario básico de sistemas distribuidos y criptografía, y disposición a razonar sobre conducta adversarial. EVM y economía de protocolos se introducen progresivamente.",
        "path_cta": "Abrir Empezá por Acá",
        "phase_label": "Fase",
        "phase_overview": "Página de fase",
        "branch_singular": "rama",
        "branch_plural": "ramas",
        "note_singular": "nota atómica",
        "note_plural": "notas atómicas",
        "branch_explore": "Abrir rama",
        "branch_notes_suffix": "notas planificadas",
        "branch_status": "skeleton listo",
        "featured_label": "Nota destacada",
        "ref_eyebrow": "Capa de referencia",
        "ref_h2": "Especificaciones antes que abstracciones",
        "ref_p": "Los registros de estándares, redes y tooling mantienen status, versiones, trust assumptions y datos sensibles a cambios de forma explícita y revisable.",
        "footer_about": "Un atlas técnico bilingüe y sin framework sobre estado, ejecución determinística, mercados verificables, seguridad y operaciones.",
        "footer_start": "Empezar acá",
        "footer_index": "Índice completo",
        "landing_title": "Elegí tu idioma",
        "landing_sub": "Blockchain Engineering Atlas",
        "title_index": "Índice de Blockchain Engineering Atlas",
        "title_notes": "Páginas",
        "tag_Orientation": "Calibrar el mapa",
        "tag_Ledger-Execution": "Hacer explícitas las transiciones",
        "tag_Identity-Authority": "Programar activos y autoridad",
        "tag_Adversarial": "Probar propiedades bajo ataque",
        "tag_Markets": "Componer máquinas de estado económicas",
        "tag_Scaling": "Separar ejecución de settlement",
        "tag_Proofs": "Verificar sin revelar todo",
        "tag_Always-on": "Medir y verificar",
        "intent_Orientation": "Prerrequisitos, vocabulario de confianza, política local/testnet-only, registros y rutas lineal o guiada por Statecraft.",
        "intent_Ledger-Execution": "Modelar estado replicado, finalidad, ejecución EVM, gas, storage y Solidity modular antes de componer finanzas.",
        "intent_Identity-Authority": "Tratar tokens, firmas, smart accounts, roles, upgrades y gobernanza como sistemas explícitos de autoridad.",
        "intent_Adversarial": "Especificar propiedades, fuzzear transiciones, reproducir exploits, corregir supuestos y conservar evidencia de regresión.",
        "intent_Markets": "Construir AMMs, lending, vaults, oráculos, stable assets y liquidaciones desde accounting e invariantes económicas.",
        "intent_Scaling": "Estudiar mercados de ordering, rollups, data availability, settlement y fallas cross-chain como un solo pipeline.",
        "intent_Proofs": "Construir circuitos chicos y auditables con verifiers on-chain, exponiendo setup, privacidad, replay y constraints.",
        "intent_Always-on": "Operar clientes tipados, indexers reorg-safe, monitores, manifests, alertas, runbooks e informes de invariantes desde v0.",
        "continuity_eyebrow": "Atlas independiente de protocol engineering",
        "continuity_h2": "Estado compartido bajo ejecución adversarial.",
        "continuity_p": "Low-Level Atlas explica la máquina; AI Atlas explica sistemas inteligentes; WebAssembly AI Atlas conecta ejecución portable y AI. Este atlas cubre estado, autoridad, mercados, proofs, settlement y operaciones.",
        "continuity_open": "Abrir atlas",
        "continuity_repo": "Repositorio",
        "spine_eyebrow": "Proyecto vertebrador",
        "spine_h2": "Statecraft Protocol · v0 → v11",
        "spine_p": "Un laboratorio local/testnet-only que crece desde signed escrow hasta activos, accounts, gobernanza, mercados, lending, mensajería L2, proofs y operaciones. Cada trust boundary queda visible.",
        "spine_cta": "Abrir roadmap de Statecraft",
        "roadmap_layer": "Módulos",
        "roadmap_branches": "Ramas",
        "roadmap_output": "Artefacto",
        "roadmap_status": "Planificado",
        "platform_eyebrow": "Mapa tecnológico",
        "platform_h2": "Capas diferentes, garantías diferentes.",
        "platform_p": "Ejecución, settlement, datos externos, estado derivado y proofs resuelven problemas distintos y cargan trust assumptions diferentes.",
        "platform_environment": "Componente",
        "platform_role": "Rol de ingeniería",
        "stability_eyebrow": "Estado de seguridad",
        "stability_h2": "Correctness no equivale a seguridad.",
        "stability_p": "Cada artefacto diferencia implementación, evidencia de tests, invariantes, historial de exploits, patch, auditoría y entorno de deployment.",
        "status_stable": "INVARIANT-TESTED",
        "status_conditional": "PRIVILEGED",
        "status_experimental": "EXPERIMENTAL",
        "status_fallback": "SOLO LOCAL / TESTNET",
    },
}
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\]\|]+)(?:\|([^\]]+))?\]\]")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
TAG_RE = re.compile(r"(?<!\w)#([A-Za-z][A-Za-z0-9_\-/]*)")


@dataclass
class Note:
    section: str
    rel_path: Path
    title: str
    slug: str
    body_md: str
    tags: list[str] = field(default_factory=list)
    frontmatter: dict = field(default_factory=dict)
    source_path: Path | None = None
    content_locale: str = DEFAULT_LOCALE
    is_fallback: bool = False

    @property
    def out_path(self) -> Path:
        return OUT / CURRENT_LOCALE / self.rel_path.with_suffix(".html")

    @property
    def url(self) -> str:
        return self.rel_path.with_suffix(".html").as_posix()


def t(key: str) -> str:
    loc = UI_STRINGS.get(CURRENT_LOCALE, UI_STRINGS[DEFAULT_LOCALE])
    return loc.get(key, UI_STRINGS[DEFAULT_LOCALE].get(key, key))


def parse_scalar(value: str):
    value = value.strip()
    if not value:
        return ""
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part.strip()) for part in inner.split(",")]
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    return value


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    m = FRONTMATTER_RE.match(raw)
    if not m:
        return {}, raw
    fm: dict = {}
    current_key: str | None = None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if line.startswith("  - ") and current_key:
            fm.setdefault(current_key, []).append(parse_scalar(line[4:]))
            continue
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            key = key.strip()
            if value.strip():
                fm[key] = parse_scalar(value)
                current_key = None
            else:
                fm[key] = []
                current_key = key
    return fm, raw[m.end():]


def title_from_markdown(body: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    if m:
        return strip_markdown_inline(m.group(1)).strip()
    return fallback


_TITLE_CACHE: dict[tuple[str, str], str] = {}


def display_title(note: Note) -> str:
    """Locale-aware title for navigation elements rendered from canonical notes."""
    if CURRENT_LOCALE == DEFAULT_LOCALE:
        return note.title
    key = (CURRENT_LOCALE, note.rel_path.as_posix())
    if key in _TITLE_CACHE:
        return _TITLE_CACHE[key]
    overlay = CONTENT_ROOT / CURRENT_LOCALE / note.rel_path
    title = note.title
    if overlay.exists():
        fm, body = parse_frontmatter(overlay.read_text(encoding="utf-8"))
        stale = str(fm.get("translation", "")).strip().lower() == "stale"
        draft = fm.get("draft") is True or str(fm.get("draft", "")).strip().lower() == "true"
        if body.strip() and not stale and not draft:
            title = str(fm.get("title") or title_from_markdown(body, note.title))
    _TITLE_CACHE[key] = title
    return title


def load_note(path: Path) -> Note:
    raw = path.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(raw)
    rel = path.relative_to(CANONICAL_CONTENT)
    title = str(fm.get("title") or title_from_markdown(body, path.stem.replace("-", " ").title()))
    tags = fm.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return Note(
        section=rel.parts[0] if rel.parts else "",
        rel_path=rel,
        title=title,
        slug=path.stem,
        body_md=body,
        tags=[str(tag).lstrip("#") for tag in tags],
        frontmatter=fm,
        source_path=path,
    )


def is_draft(note: Note) -> bool:
    value = note.frontmatter.get("draft")
    return value is True or str(value).strip().lower() == "true"


def load_notes() -> list[Note]:
    root = CANONICAL_CONTENT / SECTION
    if not root.exists():
        print(f"[error] missing content root: {root}", file=sys.stderr)
        return []
    notes = [load_note(path) for path in sorted(root.rglob("*.md"))]
    published = [n for n in notes if not is_draft(n)]
    drafts = len(notes) - len(published)
    if drafts:
        print(f"[info] skipped {drafts} draft note(s).", file=sys.stderr)
    return published


def loc_root() -> Path:
    return OUT / CURRENT_LOCALE


def branch_slug(note: Note | None) -> str:
    if note and len(note.rel_path.parts) >= 3 and note.rel_path.parts[0] == SECTION:
        return note.rel_path.parts[1]
    return ""


def page_kind(note: Note) -> str:
    branch = branch_slug(note)
    if note.slug.endswith("-registry"):
        return "registry"
    if note.rel_path.name == "index.md":
        return "index"
    if note.slug.startswith("phase-"):
        return "phase"
    if note.slug in {"start-here", "must-know"}:
        return "entry"
    if branch == "dapp-clients-indexing-and-protocol-operations":
        return "playbook"
    return "concept"


def branch_group(slug: str) -> str:
    return BRANCHES.get(slug, {}).get("group", "Always-on")


def group_label(group: str) -> str:
    return GROUP_LABELS.get(CURRENT_LOCALE, GROUP_LABELS[DEFAULT_LOCALE]).get(group, group)


def branch_label(slug: str) -> str:
    if CURRENT_LOCALE == "es" and slug in BRANCHES_ES:
        return BRANCHES_ES[slug]["label"]
    return BRANCHES.get(slug, {}).get("label", slug.replace("-", " ").title())


def branch_summary(slug: str) -> str:
    if CURRENT_LOCALE == "es" and slug in BRANCHES_ES:
        return BRANCHES_ES[slug]["summary"]
    return BRANCHES.get(slug, {}).get("summary", "")


def branch_accent(slug: str) -> str:
    return BRANCHES.get(slug, {}).get("accent", "cyan")


def build_slug_index(notes: list[Note]) -> tuple[dict[str, list[Note]], dict[str, Note]]:
    by_slug: dict[str, list[Note]] = {}
    by_path: dict[str, Note] = {}
    for note in notes:
        for key in {note.slug, note.slug.lower(), slugify(note.title)}:
            by_slug.setdefault(key, []).append(note)
        path_key = note.rel_path.with_suffix("").as_posix()
        by_path[path_key] = note
        by_path[path_key.lower()] = note
    return by_slug, by_path


def resolve_link(raw: str, source: Note, by_slug: dict[str, list[Note]], by_path: dict[str, Note]) -> Note | None:
    raw = raw.strip().removesuffix(".md")
    if "/" in raw:
        return by_path.get(raw.strip("/")) or by_path.get(raw.strip("/").lower())
    candidates = by_slug.get(raw) or by_slug.get(raw.lower()) or by_slug.get(slugify(raw))
    if not candidates:
        return None
    unique: list[Note] = []
    seen: set[str] = set()
    for candidate in candidates:
        key = candidate.rel_path.as_posix()
        if key not in seen:
            unique.append(candidate)
            seen.add(key)
    if len(unique) == 1:
        return unique[0]
    source_folder = source.rel_path.parent.as_posix()
    for candidate in unique:
        if candidate.rel_path.parent.as_posix() == source_folder:
            return candidate
    for candidate in unique:
        if candidate.section == source.section:
            return candidate
    # Ambiguous short slugs are errors. Full topic paths are the canonical form.
    return None


def rewrite_links(md_text: str, note: Note, by_slug: dict[str, list[Note]], by_path: dict[str, Note]) -> str:
    here = (loc_root() / note.rel_path).parent

    def rel_href(target: Note) -> str:
        return os.path.relpath(loc_root() / target.rel_path.with_suffix(".html"), here)

    def wikilink_sub(match: re.Match) -> str:
        target_raw = match.group(1).strip()
        label = (match.group(2) or target_raw.split("/")[-1]).strip()
        target_ref, _, anchor = target_raw.partition("#")
        target = resolve_link(target_ref, note, by_slug, by_path)
        if not target:
            return f'<span class="unresolved-link" title="Unresolved: {html.escape(target_ref)}">{html.escape(label)}</span>'
        href = rel_href(target)
        if anchor:
            href += "#" + slugify(anchor)
        return f"[{label}]({href})"

    def mdlink_sub(match: re.Match) -> str:
        label = match.group(1)
        href = match.group(2).strip()
        if href.startswith(("http://", "https://", "mailto:", "#", "/")):
            return match.group(0)
        if href.endswith(".md") or ".md#" in href:
            return f"[{label}]({href.replace('.md#', '.html#').replace('.md', '.html')})"
        return match.group(0)

    def rewrite_segment(segment: str) -> str:
        return MD_LINK_RE.sub(mdlink_sub, WIKILINK_RE.sub(wikilink_sub, segment))

    # Examples will contain literal wikilink and Markdown syntax. Never rewrite
    # fenced code; only prose segments participate in link resolution.
    parts = re.split(r"(^```[^\n]*\n.*?^```\s*$)", md_text, flags=re.MULTILINE | re.DOTALL)
    return "".join(part if index % 2 else rewrite_segment(part) for index, part in enumerate(parts))


def localized_note(note: Note) -> tuple[Note, bool]:
    if CURRENT_LOCALE == DEFAULT_LOCALE:
        return note, False
    overlay = CONTENT_ROOT / CURRENT_LOCALE / note.rel_path
    if not overlay.exists():
        return Note(
            section=note.section,
            rel_path=note.rel_path,
            title=note.title,
            slug=note.slug,
            body_md=note.body_md,
            tags=note.tags,
            frontmatter=dict(note.frontmatter),
            source_path=note.source_path,
            content_locale=DEFAULT_LOCALE,
            is_fallback=True,
        ), True
    fm, body = parse_frontmatter(overlay.read_text(encoding="utf-8"))
    overlay_draft = fm.get("draft") is True or str(fm.get("draft", "")).strip().lower() == "true"
    if str(fm.get("translation", "")).strip().lower() == "stale" or overlay_draft or not body.strip():
        return Note(
            section=note.section, rel_path=note.rel_path, title=note.title,
            slug=note.slug, body_md=note.body_md, tags=note.tags,
            frontmatter=dict(note.frontmatter), source_path=note.source_path,
            content_locale=DEFAULT_LOCALE, is_fallback=True,
        ), True
    merged = dict(note.frontmatter)
    merged.update(fm)
    title = str(merged.get("title") or title_from_markdown(body, note.title))
    return Note(
        section=note.section,
        rel_path=note.rel_path,
        title=title,
        slug=note.slug,
        body_md=body,
        tags=note.tags,
        frontmatter=merged,
        source_path=overlay,
        content_locale=CURRENT_LOCALE,
    ), False


def display_description(note: Note) -> str:
    localized, _ = localized_note(note)
    return note_description(localized)


def build_sidebar_tree(notes: list[Note]) -> dict[str, dict[str, list[Note]]]:
    tree: dict[str, dict[str, list[Note]]] = {}
    for note in notes:
        sub = "/".join(note.rel_path.parts[1:-1])
        tree.setdefault(note.section, {}).setdefault(sub, []).append(note)
    for section in tree:
        for sub in tree[section]:
            tree[section][sub].sort(key=lambda n: (int(n.frontmatter.get("order", 99)) if str(n.frontmatter.get("order", "")).isdigit() else 99, n.slug != "index", n.title.lower()))
    return tree


def branch_notes(tree: dict[str, dict[str, list[Note]]], slug: str) -> list[Note]:
    return tree.get(SECTION, {}).get(slug, [])


def branch_note_count(tree: dict[str, dict[str, list[Note]]], slug: str) -> int:
    return sum(1 for note in branch_notes(tree, slug) if note.slug != "index")


def relpath_from(note: Note | None, target: Path) -> str:
    here = (loc_root() / note.rel_path).parent if note else loc_root()
    return os.path.relpath(target, here)


def render_sidebar(tree: dict[str, dict[str, list[Note]]], current: Note | None) -> str:
    home_href = relpath_from(current, loc_root() / "index.html")
    current_branch = branch_slug(current)
    current_group = branch_group(current_branch) if current_branch else ""
    section_root = tree.get(SECTION, {}).get("", [])
    root_by_slug = {n.slug: n for n in section_root}
    entry_notes = [root_by_slug[s] for s in ("index", "start-here", "must-know") if s in root_by_slug]
    registry_notes = [n for n in section_root if n.slug.endswith("-registry") or n.slug == "statecraft-roadmap"]

    lines = ['<nav class="sidebar" id="primary-sidebar" aria-label="Primary navigation">']
    lines.append(
        '<div class="sidebar-head">'
        f'<a class="sidebar-brand" href="{html.escape(home_href)}">{icon_svg("root", "brand-icon")}'
        f'<span class="brand-text"><span class="brand-title">{html.escape(SITE_NAME)}</span><span class="brand-sub">{html.escape(t("brand_sub"))}</span></span></a>'
        f'<button class="theme-toggle" id="theme-toggle" type="button" aria-pressed="false" aria-label="{html.escape(t("theme_toggle"))}">'
        f'<span class="label-light">{icon_svg("sun")} {html.escape(t("light_mode"))}</span>'
        f'<span class="label-dark">{icon_svg("moon")} {html.escape(t("dark_mode"))}</span>'
        '<span class="toggle-pill"></span></button>'
        '</div>'
    )
    lines.append('<div class="sidebar-body">')
    lines.append(f'<a class="sidebar-home" href="{html.escape(home_href)}">{icon_svg("home")}<span>{html.escape(t("atlas_home"))}</span></a>')

    if entry_notes:
        lines.append(f'<section class="sidebar-section"><h3>{html.escape(t("entry_layer"))}</h3>')
        for note in entry_notes:
            label = t("ai_index") if note.slug == "index" else display_title(note)
            lines.append(render_sidebar_link(note, current, label=label))
        lines.append("</section>")

    lines.append(f'<section class="sidebar-section"><h3>{html.escape(t("learning_path"))}</h3>')
    for phase in PHASES:
        group = phase["key"]
        branches = [slug for slug in BRANCHES if branch_group(slug) == group and branch_notes(tree, slug)]
        phase_note = root_by_slug.get(Path(str(phase["href"])).stem)
        if not branches and not phase_note:
            continue
        count = len(branches)
        is_current_phase = bool(current and phase_note and current.rel_path == phase_note.rel_path)
        open_attr = " open" if (group == current_group and current_branch) or is_current_phase else ""
        count_html = f'<span class="count">{count}</span>' if count else ""
        lines.append(
            f'<details class="nav-group"{open_attr}><summary>'
            f'<span class="nav-summary-left">{icon_svg(str(phase["icon"]), "sec-ico")}<span><span class="phase-num">{html.escape(str(phase["num"]))}</span>{html.escape(group_label(group))}</span></span>'
            f'<span class="nav-summary-right">{count_html}{icon_svg("chevron", "chev")}</span>'
            '</summary><div class="nav-children">'
        )
        if phase_note:
            phase_href = relpath_from(current, loc_root() / phase_note.rel_path.with_suffix(".html"))
            phase_active = " active" if is_current_phase else ""
            lines.append(f'<a class="nav-leaf nav-leaf-overview{phase_active}" href="{html.escape(phase_href)}">{html.escape(t("phase_overview"))}</a>')
        for slug in branches:
            notes = branch_notes(tree, slug)
            index_note = next((n for n in notes if n.slug == "index"), notes[0])
            leaves = [n for n in notes if n.slug != "index"]
            active = " active" if current_branch == slug else ""
            open_branch = " open" if current_branch == slug else ""
            lines.append(
                f'<details class="nav-branch accent-{html.escape(branch_accent(slug))}{active}"{open_branch}>'
                '<summary>'
                f'<span class="nav-summary-left">{icon_svg(BRANCHES[slug]["icon"], "branch-ico")}<span>{html.escape(branch_label(slug))}</span></span>'
                f'<span class="nav-summary-right"><span class="count">~{int(BRANCHES[slug].get("planned_notes", 0))}</span>{icon_svg("chevron", "chev")}</span>'
                '</summary><div class="nav-leaves">'
            )
            overview_href = relpath_from(current, loc_root() / index_note.rel_path.with_suffix(".html"))
            overview_active = " active" if current and current.rel_path == index_note.rel_path else ""
            lines.append(f'<a class="nav-leaf nav-leaf-overview{overview_active}" href="{html.escape(overview_href)}">{html.escape(t("overview"))}</a>')
            for leaf in leaves:
                href = relpath_from(current, loc_root() / leaf.rel_path.with_suffix(".html"))
                leaf_active = " active" if current and current.rel_path == leaf.rel_path else ""
                leaf_title = display_title(leaf)
                visible = leaf_title if len(leaf_title) < 58 else leaf_title[:55] + "..."
                lines.append(f'<a class="nav-leaf{leaf_active}" href="{html.escape(href)}" title="{html.escape(leaf_title)}">{html.escape(visible)}</a>')
            lines.append("</div></details>")
        lines.append("</div></details>")
    lines.append("</section>")

    if registry_notes:
        open_attr = " open" if current and page_kind(current) == "registry" else ""
        lines.append(f'<section class="sidebar-section"><h3>{html.escape(t("reference_system"))}</h3>')
        lines.append(
            f'<details class="nav-group"{open_attr}><summary>'
            f'<span class="nav-summary-left">{icon_svg("database", "sec-ico")}<span>{html.escape(t("registries"))}</span></span>'
            f'<span class="nav-summary-right"><span class="count">{len(registry_notes)}</span>{icon_svg("chevron", "chev")}</span>'
            '</summary><div class="nav-children">'
        )
        for note in registry_notes:
            lines.append(render_sidebar_link(note, current, extra_class="nav-child"))
        lines.append("</div></details></section>")

    lines.append("</div>")
    lines.append(f'<div class="sidebar-footer"><span>{html.escape(t("updated_short"))}</span><span>v0 · map</span></div>')
    lines.append("</nav>")
    return "\n".join(lines)


def render_sidebar_link(note: Note, current: Note | None, label: str | None = None, extra_class: str = "sidebar-link") -> str:
    href = relpath_from(current, loc_root() / note.rel_path.with_suffix(".html"))
    active = " active" if current and current.rel_path == note.rel_path else ""
    return f'<a class="{extra_class} kind-{page_kind(note)}{active}" href="{html.escape(href)}">{html.escape(label or display_title(note))}</a>'


def breadcrumb_html(note: Note) -> str:
    crumbs = [f'<a href="{html.escape(relpath_from(note, loc_root() / "index.html"))}">{html.escape(t("bc_home"))}</a>']
    ai_index = loc_root() / SECTION / "index.html"
    crumbs.append(f'<a href="{html.escape(relpath_from(note, ai_index))}">{html.escape(t("bc_ai"))}</a>')
    slug = branch_slug(note)
    if slug:
        branch_index = loc_root() / SECTION / slug / "index.html"
        if page_kind(note) == "index":
            crumbs.append(f'<span>{html.escape(branch_label(slug))}</span>')
        else:
            crumbs.append(f'<a href="{html.escape(relpath_from(note, branch_index))}">{html.escape(branch_label(slug))}</a>')
    if not (slug and page_kind(note) == "index"):
        crumbs.append(f'<span>{html.escape(note.title)}</span>')
    return '<nav class="breadcrumbs" aria-label="Breadcrumb">' + '<span class="sep">/</span>'.join(crumbs) + "</nav>"


def reading_time_minutes(note: Note) -> int:
    if page_kind(note) in {"index", "registry"}:
        return 0
    text = strip_markdown(note.body_md)
    words = len(re.findall(r"\w+", text))
    return max(1, round(words / 220))


def note_last_modified(note: Note) -> str:
    if isinstance(note.frontmatter.get("updated"), str):
        return str(note.frontmatter["updated"])
    try:
        return date.fromtimestamp((note.source_path or (CANONICAL_CONTENT / note.rel_path)).stat().st_mtime).isoformat()
    except OSError:
        return date.today().isoformat()


def page_meta_html(note: Note) -> str:
    chips = [f'<span class="meta-chip">{html.escape(page_kind(note))}</span>']
    if note.is_fallback:
        chips.append('<span class="meta-chip status-fallback">EN fallback</span>')
    slug = branch_slug(note)
    if slug:
        chips.append(f'<span class="meta-chip accent-{html.escape(branch_accent(slug))}">{html.escape(branch_label(slug))}</span>')
    minutes = reading_time_minutes(note)
    if minutes:
        chips.append(f'<span class="meta-chip" title="{html.escape(t("reading_time_title"))}">~{minutes} {html.escape(t("min_read"))}</span>')
    if page_kind(note) not in {"index"}:
        chips.append(f'<span class="meta-chip" title="{html.escape(t("last_updated_title"))}">{html.escape(t("updated"))} {html.escape(note_last_modified(note))}</span>')
    chips.extend(f'<span class="meta-chip tag">#{html.escape(tag)}</span>' for tag in note.tags)
    return '<div class="page-meta">' + "".join(chips) + "</div>"


def extract_toc(html_body: str) -> list[tuple[int, str, str]]:
    headings = []
    for m in re.finditer(r'<h([23]) id="([^"]+)">(.*?)</h\1>', html_body, re.DOTALL):
        label = html.unescape(strip_html(m.group(3))).strip()
        if label:
            headings.append((int(m.group(1)), m.group(2), label))
    return headings[:18]


def render_toc(html_body: str) -> str:
    headings = extract_toc(html_body)
    if not headings:
        return ""
    lines = [f'<aside class="toc" aria-label="{html.escape(t("on_this_page_aria"))}"><div class="toc-inner"><h2>{html.escape(t("on_this_page"))}</h2>']
    for level, anchor, label in headings:
        lines.append(f'<a class="toc-level-{level}" href="#{html.escape(anchor)}">{html.escape(label)}</a>')
    lines.append(f'<a class="back-to-top" href="#top">{html.escape(t("back_to_top"))}</a></div></aside>')
    return "\n".join(lines)


def root_asset(root_href: str, asset_path: str) -> str:
    return f"{root_href.rstrip('/')}/{asset_path.lstrip('/')}" if root_href not in {"", "."} else asset_path.lstrip("/")


def absolute_site_url(path: str) -> str:
    return f"{SITE_URL}/{path.lstrip('/')}"


def locale_url(note: Note, loc: str) -> str:
    if note.section == "" and note.rel_path == Path("index.md"):
        return f"{SITE_URL}/{loc}/"
    return f"{SITE_URL}/{loc}/{note.url}"


def has_real_translation(note: Note, loc: str) -> bool:
    if loc == DEFAULT_LOCALE or note.section == "":
        return True
    overlay = CONTENT_ROOT / loc / note.rel_path
    if not overlay.exists():
        return False
    fm, body = parse_frontmatter(overlay.read_text(encoding="utf-8"))
    draft = fm.get("draft") is True or str(fm.get("draft", "")).strip().lower() == "true"
    return bool(body.strip()) and not draft and str(fm.get("translation", "")).strip().lower() != "stale"


def canonical_url(note: Note) -> str:
    locale = DEFAULT_LOCALE if note.is_fallback else CURRENT_LOCALE
    return locale_url(note, locale)


def site_description() -> str:
    return SITE_DESCRIPTION_ES if CURRENT_LOCALE == "es" else SITE_DESCRIPTION


def page_title(note: Note) -> str:
    slug = branch_slug(note)
    if note.section == "" and note.rel_path == Path("index.md"):
        return f"{t('home_title')} | {t('home_subtitle')}"
    if note.rel_path == Path(f"{SECTION}/index.md"):
        return f"{t('title_index')} | {SITE_NAME}"
    if page_kind(note) == "index" and slug:
        return f"{branch_label(slug)} {t('title_notes')} | {SITE_NAME}"
    if slug:
        return f"{note.title} - {branch_label(slug)} | {SITE_NAME}"
    return f"{note.title} | {SITE_NAME}"


def note_description(note: Note) -> str:
    for key in ("description", "summary"):
        if isinstance(note.frontmatter.get(key), str) and note.frontmatter[key].strip():
            return truncate(strip_html(str(note.frontmatter[key])))
    if note.section == "" and note.rel_path == Path("index.md"):
        return site_description()
    slug = branch_slug(note)
    if page_kind(note) == "index" and slug:
        return truncate(branch_summary(slug))
    paragraph = first_content_paragraph(note.body_md)
    if paragraph:
        return truncate(paragraph)
    return site_description()


def page_keywords(note: Note) -> list[str]:
    values = list(SITE_KEYWORDS)
    slug = branch_slug(note)
    if slug:
        values.append(branch_label(slug))
    values.append(note.title)
    values.extend(note.tags)
    seen: set[str] = set()
    result = []
    for value in values:
        key = str(value).lower()
        if key not in seen:
            seen.add(key)
            result.append(str(value))
    return result[:14]


def breadcrumb_items(note: Note) -> list[tuple[str, str]]:
    canonical_locale = DEFAULT_LOCALE if note.is_fallback else CURRENT_LOCALE
    items = [(t("bc_home"), f"{SITE_URL}/{canonical_locale}/")]
    if note.section:
        items.append((t("bc_ai"), f"{SITE_URL}/{canonical_locale}/{SECTION}/index.html"))
    slug = branch_slug(note)
    if slug:
        branch_url = f"{SITE_URL}/{canonical_locale}/{SECTION}/{slug}/index.html"
        if page_kind(note) == "index":
            items.append((branch_label(slug), branch_url))
        else:
            items.append((branch_label(slug), branch_url))
    if not (note.section == "" and note.rel_path == Path("index.md")) and not (slug and page_kind(note) == "index"):
        items.append((note.title, canonical_url(note)))
    return items


def json_ld_for(note: Note) -> str:
    canonical = canonical_url(note)
    site = {"@type": "WebSite", "@id": SITE_URL + "/#website", "name": SITE_NAME, "url": SITE_URL + "/"}
    author = {"@type": "Person", "@id": SITE_URL + "/#author", "name": SITE_AUTHOR}
    page_type = "WebSite" if note.section == "" else "CollectionPage" if page_kind(note) == "index" else "TechArticle"
    page = {
        "@context": "https://schema.org",
        "@type": page_type,
        "@id": canonical + ("#website" if page_type == "WebSite" else "#page"),
        "name": page_title(note),
        "headline": note.title,
        "description": note_description(note),
        "url": canonical,
        "inLanguage": note.content_locale,
        "isPartOf": site,
        "author": author,
    }
    if page_type != "WebSite":
        page["dateModified"] = note_last_modified(note)
        page["keywords"] = page_keywords(note)
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(breadcrumb_items(note))
        ],
    }
    return json.dumps([page, breadcrumb], ensure_ascii=False, separators=(",", ":"))


def seo_head(note: Note, root_href: str) -> str:
    title = page_title(note)
    description = note_description(note)
    canonical = canonical_url(note)
    kind = "article" if page_kind(note) in {"concept", "playbook", "registry", "phase", "entry"} else "website"
    og_image = absolute_site_url("assets/og-image.png")
    lines = [
        f"<title>{html.escape(title)}</title>",
        f'<meta name="description" content="{html.escape(description)}">',
        f'<meta name="author" content="{html.escape(SITE_AUTHOR)}">',
        f'<meta name="application-name" content="{html.escape(SITE_SHORT_NAME)}">',
        f'<meta name="keywords" content="{html.escape(", ".join(page_keywords(note)))}">',
        f'<meta name="theme-color" content="{THEME_COLOR}">',
        '<meta name="color-scheme" content="light dark">',
        '<meta name="referrer" content="strict-origin-when-cross-origin">',
        ('<meta name="robots" content="noindex, follow">' if note.is_fallback else '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">'),
        f'<link rel="canonical" href="{html.escape(canonical)}">',
        f'<link rel="icon" href="{html.escape(root_asset(root_href, "favicon.svg"))}" type="image/svg+xml">',
        f'<link rel="icon" sizes="192x192" href="{html.escape(root_asset(root_href, "assets/icon-192.png"))}" type="image/png">',
        f'<link rel="apple-touch-icon" href="{html.escape(root_asset(root_href, "apple-touch-icon.png"))}">',
        f'<link rel="manifest" href="{html.escape(root_asset(root_href, "site.webmanifest"))}">',
        f'<meta property="og:site_name" content="{html.escape(SITE_NAME)}">',
        f'<meta property="og:locale" content="{OG_LOCALE.get(note.content_locale, "en_US")}">',
        *[f'<meta property="og:locale:alternate" content="{OG_LOCALE[loc]}">' for loc in LOCALES if loc != note.content_locale and has_real_translation(note, loc)],
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(description)}">',
        f'<meta property="og:url" content="{html.escape(canonical)}">',
        f'<meta property="og:image" content="{html.escape(og_image)}">',
        '<meta property="og:image:type" content="image/png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{html.escape(SITE_NAME)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html.escape(title)}">',
        f'<meta name="twitter:description" content="{html.escape(description)}">',
        f'<meta name="twitter:image" content="{html.escape(og_image)}">',
        f'<script type="application/ld+json">{json_ld_for(note).replace("</", "<\\/")}</script>',
    ]
    for loc in LOCALES:
        if has_real_translation(note, loc):
            lines.append(f'<link rel="alternate" hreflang="{loc}" href="{html.escape(locale_url(note, loc))}">')
    x_default = f"{SITE_URL}/" if note.section == "" else locale_url(note, DEFAULT_LOCALE)
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{html.escape(x_default)}">')
    return "\n".join(lines)


PAGE_TEMPLATE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{seo_head}
<script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
<link rel="stylesheet" href="{css_href}?v={asset_ver}">
</head>
<body id="top" data-root="{root_href}" data-locale-root="{locale_root}" data-locale="{ui_locale}" data-content-locale="{content_locale}">
<a class="skip-link" href="#main">{skip_to_content}</a>
<div class="app {layout_class}">
{sidebar}
<div class="main-col">
<header class="topbar">
  <button id="sidebar-toggle" class="icon-btn menu-toggle" title="{nav_toggle}" aria-label="{nav_toggle}" aria-controls="primary-sidebar" aria-expanded="false">{menu_icon}</button>
  <div class="topbar-search search-shell">
    {search_icon}
    <input id="search" type="search" placeholder="{search_placeholder}" autocomplete="off" aria-label="{search_placeholder}" aria-controls="search-results" aria-expanded="false" aria-autocomplete="list">
    <kbd>⌘K</kbd>
  </div>
  <div class="topbar-actions">
    {lang_switcher}
    <a class="github-link" href="{github_url}" target="_blank" rel="noopener" aria-label="GitHub">{github_icon}<span class="gh-label">GitHub</span></a>
  </div>
</header>
<div id="search-results" role="listbox" aria-live="polite" hidden></div>
<div class="main-row">
<main class="content" id="main" tabindex="-1">
{breadcrumbs}
<header class="page-hero">
{page_meta}
</header>
<article class="{article_class}">
{body}
</article>
</main>
{toc}
</div>
</div>
</div>
<script src="{search_js_href}?v={asset_ver}"></script>
</body>
</html>
"""


def render_lang_switcher(note: Note, here: Path) -> str:
    links = []
    for loc in LOCALES:
        target = OUT / loc / note.rel_path.with_suffix(".html")
        href = os.path.relpath(target, here)
        active = loc == CURRENT_LOCALE
        links.append(
            f'<a class="lang-link{" active" if active else ""}" hreflang="{loc}" href="{html.escape(href)}" '
            f'aria-current="{"page" if active else "false"}">{html.escape(LOCALE_LABEL[loc])}</a>'
        )
    return f'<div class="lang-switch" role="group" aria-label="{html.escape(t("lang_switch_aria"))}">{"".join(links)}</div>'


def render_page(note: Note, body: str, sidebar: str, tree: dict[str, dict[str, list[Note]]], all_notes: list[Note]) -> str:
    here = note.out_path.parent
    root_href = os.path.relpath(OUT, here) or "."
    locale_root = os.path.relpath(loc_root(), here) or "."
    css_href = os.path.relpath(OUT / "assets" / "atlas.css", here)
    search_js_href = os.path.relpath(OUT / "assets" / "search.js", here)
    is_home = note.section == "" and note.rel_path == Path("index.md")
    toc = "" if is_home else render_toc(body)
    if not is_home:
        body += branch_nav_html(note, all_notes)
        body += related_notes_html(note, all_notes)
    return PAGE_TEMPLATE.format(
        lang=note.content_locale,
        seo_head=seo_head(note, root_href),
        css_href=html.escape(css_href),
        asset_ver=ASSET_VER,
        root_href=html.escape(root_href),
        locale_root=html.escape(locale_root),
        ui_locale=html.escape(CURRENT_LOCALE),
        content_locale=html.escape(note.content_locale),
        layout_class="with-toc" if toc else "no-toc",
        sidebar=sidebar,
        nav_toggle=html.escape(t("nav_toggle")),
        skip_to_content=html.escape(t("skip_to_content")),
        menu_icon=icon_svg("menu"),
        search_icon=icon_svg("search", "search-ico"),
        search_placeholder=html.escape(t("search_placeholder")),
        lang_switcher=render_lang_switcher(note, here),
        github_url=html.escape(GITHUB_URL),
        github_icon=icon_svg("github"),
        breadcrumbs="" if is_home else breadcrumb_html(note),
        page_meta="" if is_home else page_meta_html(note),
        article_class="article-home" if is_home else "article-note",
        body=body,
        toc=toc,
        search_js_href=html.escape(search_js_href),
    )


def branch_nav_html(note: Note, all_notes: list[Note]) -> str:
    if page_kind(note) not in {"concept", "playbook"}:
        return ""
    slug = branch_slug(note)
    if not slug:
        return ""
    siblings = sorted(
        [n for n in all_notes if branch_slug(n) == slug and page_kind(n) in {"concept", "playbook"}],
        key=lambda n: (int(n.frontmatter.get("order", 99)) if str(n.frontmatter.get("order", "")).isdigit() else 99, n.title.lower()),
    )
    try:
        idx = next(i for i, n in enumerate(siblings) if n.rel_path == note.rel_path)
    except StopIteration:
        return ""
    here = note.out_path.parent
    parts = ['<nav class="branch-nav" aria-label="Within this branch">']
    prev_note = siblings[idx - 1] if idx > 0 else None
    next_note = siblings[idx + 1] if idx + 1 < len(siblings) else None
    if prev_note:
        href = os.path.relpath(loc_root() / prev_note.rel_path.with_suffix(".html"), here)
        parts.append(f'<a class="branch-nav-link" href="{html.escape(href)}"><span>{html.escape(t("previous"))}</span><strong>{html.escape(display_title(prev_note))}</strong></a>')
    else:
        parts.append('<span></span>')
    if next_note:
        href = os.path.relpath(loc_root() / next_note.rel_path.with_suffix(".html"), here)
        parts.append(f'<a class="branch-nav-link next" href="{html.escape(href)}"><span>{html.escape(t("next"))}</span><strong>{html.escape(display_title(next_note))}</strong></a>')
    parts.append("</nav>")
    return "\n" + "".join(parts)


def related_notes_html(note: Note, all_notes: list[Note]) -> str:
    if page_kind(note) not in {"concept", "playbook", "phase", "entry"}:
        return ""
    note_tags = {tag.lower() for tag in note.tags}
    slug = branch_slug(note)
    scored = []
    for other in all_notes:
        if other.rel_path == note.rel_path or page_kind(other) in {"index", "registry"}:
            continue
        score = 0
        if slug and branch_slug(other) == slug:
            score += 5
        score += len(note_tags.intersection({tag.lower() for tag in other.tags})) * 3
        if score:
            scored.append((score, other.title.lower(), other))
    if not scored:
        return ""
    here = note.out_path.parent
    cards = []
    for _, _, other in sorted(scored, key=lambda item: (-item[0], item[1]))[:4]:
        href = os.path.relpath(loc_root() / other.rel_path.with_suffix(".html"), here)
        label = branch_label(branch_slug(other)) if branch_slug(other) else t("bc_ai")
        cards.append(
            f'<a class="related-card" href="{html.escape(href)}"><span>{html.escape(label)}</span>'
            f'<strong>{html.escape(display_title(other))}</strong><small>{html.escape(display_description(other))}</small></a>'
        )
    return f'\n<section class="related-notes"><h2>{html.escape(t("related_notes"))}</h2><div class="related-grid">{"".join(cards)}</div></section>'


def root_by_slug_for_branch(tree: dict[str, dict[str, list[Note]]], slug: str) -> Note | None:
    notes_for_branch = branch_notes(tree, slug)
    return next((n for n in notes_for_branch if n.slug == "index"), None)


def build_home(tree: dict[str, dict[str, list[Note]]], notes: list[Note]) -> str:
    section_root = tree.get(SECTION, {}).get("", [])
    root_by_slug = {n.slug: n for n in section_root}
    registry_notes = [n for n in section_root if n.slug.endswith("-registry") or n.slug == "statecraft-roadmap"]
    atomic_count = sum(
        1 for note in notes
        if len(note.rel_path.parts) == 3 and note.rel_path.name != "index.md"
    )
    lines: list[str] = []

    lines.append('<section class="home-hero compiled-hero state-hero">')
    lines.append('<div class="hero-copy">')
    lines.append('<div class="hero-crumb"><span>blockchain.trace</span><span>/</span><span>state-transition</span><span>/</span><span>block #0</span></div>')
    lines.append(f'<h1>{html.escape(t("home_title"))}</h1>')
    lines.append(f'<p class="hero-subtitle">{html.escape(t("home_subtitle"))}</p>')
    lines.append(f'<p class="lede">{html.escape(t("home_lede"))}</p>')
    lines.append('<div class="cta-row">')
    lines.append(f'<a class="btn btn-primary" href="{SECTION}/start-here.html">{icon_svg("compass")}{html.escape(t("home_explore"))}</a>')
    lines.append(f'<a class="btn btn-ghost" href="{SECTION}/statecraft-roadmap.html">{icon_svg("workflow")}{html.escape(t("home_playbooks"))}</a>')
    lines.append('</div></div>')
    lines.append(
        f'<div class="execution-map state-transition-map" aria-label="{html.escape(t("scheme_aria"))}">'
        f'<div class="trace-row"><span class="trace-index">01</span><span class="lane-label tech-badge tx">TX</span><strong>{html.escape(t("scheme_signed"))}</strong><small>{html.escape(t("scheme_meta"))}</small></div>'
        f'<div class="trace-connector"><span>{html.escape(t("scheme_execution"))}</span></div>'
        f'<div class="trace-row"><span class="trace-index">02</span><span class="lane-label tech-badge evm">EVM</span><strong>{html.escape(t("scheme_trace"))}</strong><small>{html.escape(t("scheme_frame"))}</small></div>'
        '<div class="state-diff"><span>slot 0x02</span><del>0x0017</del><span>→</span><ins>0x0018</ins></div>'
        f'<div class="boundary"><span>{html.escape(t("scheme_checkpoint"))}</span></div>'
        f'<div class="trace-row finalized"><span class="trace-index">03</span><span class="lane-label tech-badge l1">L1</span><strong>{html.escape(t("scheme_finality"))}</strong><small>{html.escape(t("scheme_progress"))}</small></div>'
        f'<div class="accelerator-rail"><span class="tech-badge l1">L1</span><span class="tech-badge l2">L2</span><span class="tech-badge evm">EVM</span><span class="tech-badge verified">VERIFIED</span><span class="tech-badge testnet">TESTNET</span><span class="tech-badge local">{html.escape(t("scheme_local"))}</span></div>'
        '</div>'
    )
    lines.append('<div class="hero-stats">')
    for value, label, icon in (
        (len(notes), t("stat_pages"), "file"),
        (len(BRANCHES), t("stat_branches"), "nodes"),
        (len(SPINE_ROADMAP), t("stat_milestones"), "workflow"),
        (atomic_count, t("stat_atomic"), "chip"),
    ):
        lines.append(f'<div class="hero-stat">{icon_svg(icon)}<div><strong>{value}</strong><span>{html.escape(label)}</span></div></div>')
    lines.append('</div></section>')

    scope_cards = {
        "en": (
            ("EVM-first, not Ethereum-only", "Ethereum and the EVM form the practical spine; BNB Chain, Base, Optimism, Arbitrum, Polygon, ZK rollups, Solana, Cosmos/IBC, and Bitcoin provide explicit contrasts."),
            ("Protocol engineering, not investing", "Tokens and markets appear as state, accounting, authority, incentive, and attack surfaces — never as price calls, trading advice, or real-funds opportunities."),
            ("Adversarial execution", "Contracts cannot choose transaction order, trust external calls, repair every deployed mistake, or assume oracles, bridges, sequencers, frontends, and admins are neutral."),
        ),
        "es": (
            ("EVM-first, no Ethereum-only", "Ethereum y la EVM forman la columna práctica; BNB Chain, Base, Optimism, Arbitrum, Polygon, ZK rollups, Solana, Cosmos/IBC y Bitcoin aportan contrastes explícitos."),
            ("Ingeniería de protocolos, no inversión", "Tokens y mercados aparecen como superficies de estado, accounting, autoridad, incentivos y ataques; nunca como precios, trading o fondos reales."),
            ("Ejecución adversarial", "Los contratos no eligen el ordering, no pueden confiar en llamadas externas ni asumir neutralidad de oráculos, bridges, sequencers, frontends y admins."),
        ),
    }
    lines.append('<section class="scope-banner"><div class="scope-grid">')
    for title, copy in scope_cards.get(CURRENT_LOCALE, scope_cards[DEFAULT_LOCALE]):
        lines.append(f'<article><h2>{html.escape(title)}</h2><p>{html.escape(copy)}</p></article>')
    lines.append(f'</div><div class="safety-ribbon"><span class="tech-badge risk">RISK</span><strong>{html.escape(t("safety_notice"))}</strong></div></section>')

    lines.append('<section class="continuity-banner">')
    lines.append(f'<span class="section-eyebrow">{html.escape(t("continuity_eyebrow"))}</span>')
    lines.append(f'<h2>{html.escape(t("continuity_h2"))}</h2><p>{html.escape(t("continuity_p"))}</p>')
    lines.append('<div class="atlas-continuity-grid">')
    for atlas in RELATED_ATLASES:
        copy = atlas.get(CURRENT_LOCALE, atlas[DEFAULT_LOCALE])
        site_href = f'{atlas["site"]}/{CURRENT_LOCALE}/index.html'
        lines.append(
            f'<article class="atlas-card atlas-{html.escape(str(atlas["accent"]))}">'
            f'<span class="atlas-sequence">{html.escape(str(atlas["key"]))}</span>'
            f'<h3>{html.escape(str(copy["title"]))}</h3><p>{html.escape(str(copy["summary"]))}</p>'
            f'<div><a href="{html.escape(site_href)}" target="_blank" rel="noopener">{html.escape(t("continuity_open"))}{icon_svg("arrow")}</a>'
            f'<a href="{html.escape(str(atlas["github"]))}" target="_blank" rel="noopener">{html.escape(t("continuity_repo"))}</a></div></article>'
        )
    lines.append('</div></section>')

    lines.append('<section class="path-intro">')
    lines.append(
        f'<div><span class="section-eyebrow">{html.escape(t("path_eyebrow"))}</span><h2>{html.escape(t("path_h2"))}</h2>'
        f'<p>{html.escape(t("path_p"))}</p><p class="path-prereq"><strong>{html.escape(t("prereq_label"))}:</strong> {html.escape(t("prereq_copy"))}</p></div>'
    )
    lines.append(f'<a class="path-intro-cta" href="{SECTION}/start-here.html">{html.escape(t("path_cta"))}{icon_svg("arrow")}</a>')
    lines.append('</section>')

    spine_index = root_by_slug.get("statecraft-roadmap")
    if spine_index:
        lines.append('<section class="spine-section" id="statecraft">')
        lines.append(f'<span class="section-eyebrow">{html.escape(t("spine_eyebrow"))}</span><h2>{html.escape(t("spine_h2"))}</h2><p>{html.escape(t("spine_p"))}</p>')
        lines.append('<div class="spine-roadmap">')
        for step in SPINE_ROADMAP:
            copy = step.get(CURRENT_LOCALE, step[DEFAULT_LOCALE])
            branch_links = []
            for slug in step["branches"]:
                branch_links.append(f'<a href="{SECTION}/{html.escape(str(slug))}/index.html">{html.escape(branch_label(str(slug)))}</a>')
            lines.append(
                f'<article class="spine-step"><header class="spine-step-head">{icon_svg(str(step["icon"]))}'
                f'<span class="spine-version">{html.escape(str(step["version"]))}</span><span class="roadmap-status">{html.escape(t("roadmap_status"))}</span></header>'
                f'<h3>{html.escape(str(copy["title"]))}</h3>'
                f'<dl><div><dt>{html.escape(t("roadmap_layer"))}</dt><dd>{html.escape(str(copy["modules"]))}</dd></div>'
                f'<div><dt>{"Invariante" if CURRENT_LOCALE == "es" else "Invariant"}</dt><dd>{html.escape(str(copy["invariant"]))}</dd></div>'
                f'<div><dt>{"Nuevo threat model" if CURRENT_LOCALE == "es" else "New threat model"}</dt><dd>{html.escape(str(copy["threat"]))}</dd></div>'
                f'<div><dt>{html.escape(t("roadmap_output"))}</dt><dd>{html.escape(str(copy["artifact"]))}</dd></div></dl>'
                f'<div class="roadmap-branches"><span>{html.escape(t("roadmap_branches"))}</span>{"".join(branch_links)}</div></article>'
            )
        lines.append('</div>')
        lines.append(f'<a class="spine-cta" href="{html.escape(spine_index.url)}">{html.escape(t("spine_cta"))}{icon_svg("arrow")}</a>')
        lines.append('</section>')

    projects = {
        "en": ("Signed Escrow", "Commit-Reveal Auction", "Merkle Distributor", "Modular Smart Account", "Governed Treasury", "Constant-Product AMM", "ERC-4626 Vault", "Collateralized Lending Market", "Verifiable Random Raffle", "Batch Intent Auction", "Cross-Chain State Mirror", "ZK Eligibility Registry", "Protocol Operations Console"),
        "es": ("Signed Escrow", "Commit-Reveal Auction", "Merkle Distributor", "Modular Smart Account", "Governed Treasury", "Constant-Product AMM", "ERC-4626 Vault", "Collateralized Lending Market", "Verifiable Random Raffle", "Batch Intent Auction", "Cross-Chain State Mirror", "ZK Eligibility Registry", "Protocol Operations Console"),
    }
    lines.append('<section class="project-lab-section">')
    lines.append(f'<span class="section-eyebrow">{"Laboratorios intermedios" if CURRENT_LOCALE == "es" else "Intermediate protocol labs"}</span>')
    lines.append(f'<h2>{"Aislar el mecanismo antes de integrarlo." if CURRENT_LOCALE == "es" else "Isolate the mechanism before integrating it."}</h2>')
    lines.append(f'<p>{"Cada proyecto es local-only o testnet-only, especifica invariantes y threat model, y luego alimenta un milestone de Statecraft." if CURRENT_LOCALE == "es" else "Every project is local-only or testnet-only, names invariants and a threat model, and then feeds a Statecraft milestone."}</p>')
    lines.append('<div class="project-chip-grid">')
    for index, project in enumerate(projects.get(CURRENT_LOCALE, projects[DEFAULT_LOCALE]), 1):
        lines.append(f'<span><b>{index:02d}</b>{html.escape(project)}</span>')
    lines.append('</div></section>')

    stability = (
        ("stable", t("status_stable"), "Properties exercised", "Stateful tests continuously exercise stated invariants; this is evidence, not an audit or proof of economic safety."),
        ("conditional", t("status_conditional"), "Authority disclosed", "Owners, multisigs, timelocks, guardians, upgrade keys, oracle operators, and sequencers remain visible."),
        ("experimental", t("status_experimental"), "Research surface", "Intents, interoperability, and proof systems carry dated status and explicit assumptions before integration."),
        ("fallback", t("status_fallback"), "No real funds", "Every project runs on Anvil, controlled simulations, maintained testnets, or local forks with fake fixtures."),
    )
    stability_es = (
        "Los tests stateful ejercitan invariantes declaradas; es evidencia, no una auditoría ni prueba de seguridad económica.",
        "Owners, multisigs, timelocks, guardians, upgrade keys, operadores de oráculo y sequencers quedan visibles.",
        "Intents, interoperabilidad y proof systems llevan estado fechado y supuestos explícitos antes de integrarse.",
        "Cada proyecto corre sobre Anvil, simulaciones, testnets vigentes o forks locales con fixtures falsos.",
    )
    stability_tech_es = (
        "Propiedades ejercitadas",
        "Autoridad declarada",
        "Superficie de investigación",
        "Sin fondos reales",
    )
    lines.append('<section class="stability-section">')
    lines.append(f'<span class="section-eyebrow">{html.escape(t("stability_eyebrow"))}</span><h2>{html.escape(t("stability_h2"))}</h2><p>{html.escape(t("stability_p"))}</p>')
    lines.append('<div class="stability-grid">')
    for index, (status, label, tech, description) in enumerate(stability):
        if CURRENT_LOCALE == "es":
            description = stability_es[index]
            tech = stability_tech_es[index]
        lines.append(f'<article class="stability-card status-{status}"><span>{html.escape(label)}</span><h3>{html.escape(tech)}</h3><p>{html.escape(description)}</p></article>')
    lines.append('</div></section>')

    trust_rows = {
        "en": (
            ("EVM contract", "Deployed code, compiler assumptions, and explicit rules"),
            ("Oracle", "Data quality, freshness, availability, and operator model"),
            ("Multisig", "Signer independence, threshold, key security, and coordination"),
            ("Timelock", "Delay integrity, queued operation visibility, and exit capacity"),
            ("L2 sequencer", "Temporary ordering, censorship resistance, and liveness"),
            ("Bridge", "Verification model, finality, relayers or validators, and admin keys"),
            ("Frontend", "Transactions proposed and data represented to the user"),
            ("RPC", "Availability, completeness, consistency, and honest responses"),
            ("Indexer", "Correct derivation, backfills, reconciliation, and reorg handling"),
            ("Governance", "Participation, delegation, quorum, execution, and capture resistance"),
        ),
        "es": (
            ("Contrato EVM", "Código desplegado, supuestos del compiler y reglas explícitas"),
            ("Oráculo", "Calidad, frescura, disponibilidad y modelo de operadores"),
            ("Multisig", "Independencia, threshold, seguridad de keys y coordinación"),
            ("Timelock", "Integridad del delay, visibilidad y capacidad de salida"),
            ("Sequencer L2", "Ordering temporal, resistencia a censura y liveness"),
            ("Bridge", "Modelo de verificación, finalidad, relayers/validators y admin keys"),
            ("Frontend", "Transacciones propuestas y datos representados al usuario"),
            ("RPC", "Disponibilidad, completitud, consistencia y respuestas honestas"),
            ("Indexer", "Derivación correcta, backfills, reconciliación y reorgs"),
            ("Gobernanza", "Participación, delegación, quorum, ejecución y captura"),
        ),
    }
    lines.append('<section class="trust-section">')
    lines.append(f'<span class="section-eyebrow">{"Mapa de confianza" if CURRENT_LOCALE == "es" else "Trust map"}</span>')
    lines.append(f'<h2>{"Trustless describe una propiedad acotada, no todo el sistema." if CURRENT_LOCALE == "es" else "Trustless describes a bounded property, not the whole system."}</h2>')
    lines.append(f'<p>{"Cada componente desplaza confianza; esta tabla es un modelo mental, no una garantía uniforme." if CURRENT_LOCALE == "es" else "Each component relocates trust; this table is a mental model, not a claim of uniform guarantees."}</p>')
    lines.append(f'<div class="platform-table trust-table" role="table"><div class="platform-row platform-head" role="row"><span role="columnheader">{"Componente" if CURRENT_LOCALE == "es" else "Component"}</span><span role="columnheader">{"Qué se confía" if CURRENT_LOCALE == "es" else "What remains trusted"}</span></div>')
    for component, assumption in trust_rows.get(CURRENT_LOCALE, trust_rows[DEFAULT_LOCALE]):
        lines.append(f'<div class="platform-row" role="row"><strong role="cell">{html.escape(component)}</strong><span role="cell">{html.escape(assumption)}</span></div>')
    lines.append('</div></section>')

    platform_roles = {
        "en": (
            ("Solidity", "Protocol rules compiled to deterministic EVM bytecode."),
            ("Foundry", "Builds, tests, fuzzing, invariants, scripts, local nodes, and forked state."),
            ("OpenZeppelin", "Versioned building blocks whose assumptions and upgrade boundaries remain reviewable."),
            ("viem", "Typed off-chain simulation, signing, submission, receipts, logs, and RPC interaction."),
            ("Anvil", "Disposable local execution with deterministic accounts and controlled failure injection."),
            ("L1", "Canonical settlement, data publication, and finality for the studied execution path."),
            ("L2", "Scalable execution with sequencer, bridge, proof, and upgrade assumptions."),
            ("Oracle", "External facts whose quality, freshness, and availability contracts cannot guarantee alone."),
            ("Indexer", "Queryable derived state that must reconcile across reorgs and backfills."),
            ("ZK proof", "Compact verification of constrained computation or private witness knowledge."),
        ),
        "es": (
            ("Solidity", "Reglas del protocolo compiladas a bytecode EVM determinístico."),
            ("Foundry", "Builds, tests, fuzzing, invariantes, scripts, nodos locales y estado forkeado."),
            ("OpenZeppelin", "Building blocks versionados con supuestos y límites de upgrade revisables."),
            ("viem", "Simulación, firma, envío, receipts, logs e interacción RPC tipada off-chain."),
            ("Anvil", "Ejecución local descartable con cuentas deterministas y failure injection controlado."),
            ("L1", "Settlement canónico, publicación de datos y finalidad del camino estudiado."),
            ("L2", "Ejecución escalable con supuestos de sequencer, bridge, proofs y upgrades."),
            ("Oráculo", "Hechos externos cuya calidad, frescura y disponibilidad el contrato no garantiza solo."),
            ("Indexer", "Estado derivado consultable que reconcilia reorgs y backfills."),
            ("ZK proof", "Verificación compacta de cómputo restringido o conocimiento de un witness privado."),
        ),
    }
    lines.append('<section class="platform-section">')
    lines.append(f'<span class="section-eyebrow">{html.escape(t("platform_eyebrow"))}</span><h2>{html.escape(t("platform_h2"))}</h2><p>{html.escape(t("platform_p"))}</p>')
    lines.append(f'<div class="platform-table" role="table"><div class="platform-row platform-head" role="row"><span role="columnheader">{html.escape(t("platform_environment"))}</span><span role="columnheader">{html.escape(t("platform_role"))}</span></div>')
    for environment, role in platform_roles.get(CURRENT_LOCALE, platform_roles[DEFAULT_LOCALE]):
        lines.append(f'<div class="platform-row" role="row"><strong role="cell">{html.escape(environment)}</strong><span role="cell">{html.escape(role)}</span></div>')
    lines.append('</div></section>')

    for phase in PHASES:
        group = str(phase["key"])
        branches = [slug for slug in BRANCHES if branch_group(slug) == group and branch_notes(tree, slug)]
        entry_cards = ORIENTATION_ENTRY_CARDS if group == "Orientation" else []
        if not branches and not entry_cards:
            continue
        lines.append(f'<section class="phase-section" id="phase-{slugify(group)}">')
        lines.append(
            '<header class="phase-section-head">'
            f'<div class="phs-num">{html.escape(str(phase["num"]))}</div><div>'
            f'<div class="phs-eyebrow">{html.escape(t("phase_label"))} {html.escape(str(phase["num"]))} · {html.escape(t("tag_" + group))}</div>'
            f'<h2>{html.escape(group_label(group))}</h2><p>{html.escape(t("intent_" + group))}</p></div>'
            f'<a class="phs-open" href="{html.escape(str(phase["href"]))}">{html.escape(t("phase_overview"))}{icon_svg("arrow")}</a>'
            '</header><div class="branch-grid">'
        )
        for slug, icon, accent in entry_cards:
            note = root_by_slug.get(slug)
            if not note:
                continue
            label = t("ai_index") if slug == "index" else display_title(note)
            lines.append(
                f'<a class="branch-card entry-card accent-{accent}" href="{html.escape(note.url)}">'
                f'<div class="bc-head"><span class="bc-icon">{icon_svg(icon)}</span><span class="bc-status">{html.escape(t("branch_status"))}</span></div>'
                f'<h3>{html.escape(label)}</h3><p>{html.escape(display_description(note))}</p>'
                f'<span class="bc-link">{html.escape(t("branch_explore"))}{icon_svg("arrow")}</span></a>'
            )
        for slug in branches:
            index_note = next((n for n in branch_notes(tree, slug) if n.slug == "index"), None)
            href = index_note.url if index_note else f"{SECTION}/{slug}/index.html"
            planned = int(BRANCHES[slug].get("planned_notes", 0))
            lines.append(
                f'<a class="branch-card accent-{html.escape(branch_accent(slug))}" href="{html.escape(href)}">'
                f'<div class="bc-head"><span class="bc-icon">{icon_svg(BRANCHES[slug]["icon"])}</span><span class="bc-status">{html.escape(t("branch_status"))}</span></div>'
                f'<h3>{html.escape(branch_label(slug))}</h3><p>{html.escape(branch_summary(slug))}</p>'
                f'<div class="bc-foot"><span class="bc-count">~{planned} {html.escape(t("branch_notes_suffix"))}</span>'
                f'<span class="bc-link">{html.escape(t("branch_explore"))}{icon_svg("arrow")}</span></div></a>'
            )
        lines.append('</div></section>')

    if registry_notes:
        lines.append('<section class="reference-panel" id="registries">')
        lines.append(f'<span class="section-eyebrow">{html.escape(t("ref_eyebrow"))}</span><h2>{html.escape(t("ref_h2"))}</h2><p>{html.escape(t("ref_p"))}</p><div class="reference-list">')
        for note in registry_notes:
            lines.append(f'<a href="{html.escape(note.url)}">{html.escape(display_title(note))}</a>')
        lines.append('</div></section>')

    lines.append('<footer class="home-footer">')
    lines.append(f'<div><strong>{html.escape(SITE_NAME)}</strong><p>{html.escape(t("footer_about"))}</p></div>')
    lines.append(f'<div class="footer-links"><a href="{html.escape(GITHUB_URL)}" target="_blank" rel="noopener">GitHub</a><a href="{SECTION}/start-here.html">{html.escape(t("footer_start"))}</a><a href="{SECTION}/index.html">{html.escape(t("footer_index"))}</a></div>')
    lines.append('</footer>')
    return "\n".join(lines)


def count_label(count: int, singular_key: str, plural_key: str) -> str:
    return f"{count} {t(singular_key) if count == 1 else t(plural_key)}"


def md_to_html(md_text: str) -> str:
    try:
        import markdown  # type: ignore

        return markdown.Markdown(
            extensions=["extra", "tables", "fenced_code", "sane_lists", "toc"],
            extension_configs={"toc": {"permalink": False, "slugify": lambda value, separator: slugify(value)}},
        ).convert(md_text)
    except Exception:
        return simple_markdown_to_html(md_text)


def simple_markdown_to_html(md_text: str) -> str:
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    paragraph: list[str] = []
    code: list[str] = []
    in_code = False
    code_lang = ""

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            out.append("<p>" + parse_inline(" ".join(line.strip() for line in paragraph)) + "</p>")
            paragraph = []

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_code:
                out.append(f'<pre><code class="language-{html.escape(code_lang)}">{html.escape("\\n".join(code))}</code></pre>')
                code = []
                code_lang = ""
                in_code = False
            else:
                flush_paragraph()
                in_code = True
                code_lang = stripped[3:].strip()
            i += 1
            continue
        if in_code:
            code.append(line)
            i += 1
            continue
        if not stripped:
            flush_paragraph()
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            label = strip_markdown_inline(heading.group(2))
            out.append(f'<h{level} id="{slugify(label)}">{parse_inline(heading.group(2))}</h{level}>')
            i += 1
            continue
        if stripped.startswith(">"):
            flush_paragraph()
            quotes = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quotes.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote><p>" + parse_inline(" ".join(quotes)) + "</p></blockquote>")
            continue
        if is_table_start(lines, i):
            flush_paragraph()
            headers = split_table_row(lines[i])
            aligns = split_table_row(lines[i + 1])
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i]:
                rows.append(split_table_row(lines[i]))
                i += 1
            out.append(render_table(headers, aligns, rows))
            continue
        ul_match = re.match(r"^[-*+]\s+(.+)$", stripped)
        ol_match = re.match(r"^\d+\.\s+(.+)$", stripped)
        if ul_match or ol_match:
            flush_paragraph()
            tag = "ol" if ol_match else "ul"
            pattern = r"^\d+\.\s+(.+)$" if ol_match else r"^[-*+]\s+(.+)$"
            items: list[str] = []
            current: str | None = None
            while i < len(lines):
                s = lines[i].strip()
                m = re.match(pattern, s)
                if m:
                    if current is not None:
                        items.append(current)
                    current = m.group(1)
                    i += 1
                    continue
                # Lazy continuation: a wrapped line that is not a new block joins
                # the current item (mirrors how real Markdown treats soft wraps).
                if (current is not None and s and "|" not in s
                        and not s.startswith(("#", ">", "```", "- ", "* ", "+ "))
                        and not re.match(r"^\d+\.\s", s)):
                    current += " " + s
                    i += 1
                    continue
                break
            if current is not None:
                items.append(current)
            out.append(f"<{tag}>" + "".join("<li>" + parse_inline(it) + "</li>" for it in items) + f"</{tag}>")
            continue
        paragraph.append(line)
        i += 1
    flush_paragraph()
    return "\n".join(out)


def is_table_start(lines: list[str], i: int) -> bool:
    if i + 1 >= len(lines) or "|" not in lines[i]:
        return False
    return bool(re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", lines[i + 1]))


def split_table_row(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def render_table(headers: list[str], aligns: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{parse_inline(cell)}</th>" for cell in headers)
    body_rows = []
    for row in rows:
        body_rows.append("<tr>" + "".join(f"<td>{parse_inline(cell)}</td>" for cell in row) + "</tr>")
    return "<table><thead><tr>" + head + "</tr></thead><tbody>" + "".join(body_rows) + "</tbody></table>"


def parse_inline(text: str) -> str:
    code_tokens: list[str] = []

    def code_sub(match: re.Match) -> str:
        code_tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"@@CODE{len(code_tokens)-1}@@"

    text = re.sub(r"`([^`]+)`", code_sub, text)
    safe = html.escape(text, quote=False)
    safe = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", lambda m: f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}">', safe)
    safe = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{html.escape(html.unescape(m.group(2)), quote=True)}">{m.group(1)}</a>', safe)
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", safe)
    for idx, token in enumerate(code_tokens):
        safe = safe.replace(f"@@CODE{idx}@@", token)
    return safe


def strip_markdown_inline(text: str) -> str:
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_~#>`]", "", text)
    return html.unescape(text).strip()


def strip_markdown(text: str) -> str:
    text = FRONTMATTER_RE.sub("", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = WIKILINK_RE.sub(lambda m: m.group(2) or m.group(1).split("/")[-1], text)
    text = re.sub(r"^#{1,6}\s+.*$", "", text, flags=re.MULTILINE)
    text = TAG_RE.sub(r"\1", text)
    return normalize_ws(text)


def first_content_paragraph(md_text: str) -> str:
    cleaned = strip_markdown(md_text)
    for block in re.split(r"\n\s*\n", cleaned):
        block = normalize_ws(block)
        if len(block) >= 40:
            return block
    return cleaned[:180]


def strip_html(value: str) -> str:
    return re.sub(r"<[^>]+>", " ", value)


def normalize_ws(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def truncate(value: str, limit: int = 165) -> str:
    value = normalize_ws(value)
    if len(value) <= limit:
        return value
    clipped = value[: limit - 1]
    if " " in clipped:
        clipped = clipped.rsplit(" ", 1)[0]
    return clipped.rstrip(".,;:-") + "..."


def slugify(value: str) -> str:
    value = strip_markdown_inline(value).lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "section"


def compute_asset_version() -> str:
    h = hashlib.sha1()
    for path in (STATIC / "assets" / "atlas.css", STATIC / "assets" / "search.js", STATIC / "favicon.svg"):
        if path.exists():
            h.update(path.read_bytes())
    return h.hexdigest()[:10]


def copy_static_assets() -> None:
    if not STATIC.exists():
        return
    for path in STATIC.rglob("*"):
        if path.is_dir():
            continue
        target = OUT / path.relative_to(STATIC)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def write_manifest() -> None:
    manifest = {
        "name": SITE_NAME,
        "short_name": SITE_SHORT_NAME,
        "description": SITE_DESCRIPTION,
        "start_url": "./",
        "display": "standalone",
        "background_color": "#090D12",
        "theme_color": THEME_COLOR,
        "icons": [
            {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"},
            {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
    }
    (OUT / "site.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def xml_escape(value: str) -> str:
    return html.escape(value, quote=True)


def write_sitemap(notes: list[Note]) -> None:
    build_date = "2026-07-18"
    pages: list[tuple[str, str]] = [(SITE_URL + "/", build_date)]
    pages.extend((f"{SITE_URL}/{loc}/", build_date) for loc in LOCALES)
    for note in notes:
        for loc in LOCALES:
            if not has_real_translation(note, loc):
                continue
            lastmod = note_last_modified(note)
            if loc != DEFAULT_LOCALE:
                overlay = CONTENT_ROOT / loc / note.rel_path
                if overlay.exists():
                    fm, _ = parse_frontmatter(overlay.read_text(encoding="utf-8"))
                    lastmod = str(fm.get("updated") or lastmod)
            pages.append((locale_url(note, loc), lastmod))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, lastmod in pages:
        lines.append("  <url>")
        lines.append(f"    <loc>{xml_escape(url)}</loc>")
        lines.append(f"    <lastmod>{html.escape(lastmod)}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>\n")
    (OUT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")


def write_robots() -> None:
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {absolute_site_url('sitemap.xml')}\n", encoding="utf-8")


def write_language_landing() -> None:
    global CURRENT_LOCALE
    CURRENT_LOCALE = DEFAULT_LOCALE
    links = "".join(f'<a class="lang-choice" href="{loc}/" hreflang="{loc}">{html.escape(LOCALE_NAME[loc])}</a>' for loc in LOCALES)
    alts = "\n".join(f'<link rel="alternate" hreflang="{loc}" href="{SITE_URL}/{loc}/">' for loc in LOCALES)
    html_doc = f"""<!doctype html>
<html lang="{DEFAULT_LOCALE}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(SITE_NAME)}</title>
<meta name="description" content="{html.escape(SITE_DESCRIPTION)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{SITE_URL}/">
{alts}
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="{THEME_COLOR}">
<style>
html,body{{height:100%;margin:0}}body{{display:grid;place-items:center;background:#090D12;color:#E7EDF4;font-family:Inter,system-ui,sans-serif;padding:24px}}.landing{{display:grid;gap:18px;text-align:center}}.landing-sub{{color:#D8A84E;font-family:ui-monospace,SFMono-Regular,monospace;font-weight:800;letter-spacing:.08em;text-transform:uppercase}}h1{{font-size:2rem;margin:0}}.lang-choices{{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}}.lang-choice{{color:#E7EDF4;text-decoration:none;border:1px solid #293746;background:#111821;padding:10px 18px;border-radius:6px;font-weight:800}}.lang-choice:hover{{border-color:#D8A84E;color:#D8A84E}}
</style>
<script>
(function(){{var locales={json.dumps(list(LOCALES))};var saved;try{{saved=localStorage.getItem('preferred-locale')}}catch(e){{}}var nav=(navigator.language||'en').slice(0,2).toLowerCase();var pick=(saved&&locales.indexOf(saved)>=0)?saved:(locales.indexOf(nav)>=0?nav:'{DEFAULT_LOCALE}');location.replace(pick+'/');}})();
</script>
</head>
<body><main class="landing"><div class="landing-sub">{html.escape(t("landing_sub"))}</div><h1>{html.escape(t("landing_title"))}</h1><div class="lang-choices">{links}</div></main></body>
</html>
"""
    (OUT / "index.html").write_text(html_doc, encoding="utf-8")


def redirect_html(target: str) -> str:
    target_attr = html.escape(target, quote=True)
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<title>Redirecting...</title><link rel="canonical" href="{target_attr}">'
        '<meta name="robots" content="noindex, follow">'
        f'<meta http-equiv="refresh" content="0; url={target_attr}">'
        f'<script>location.replace({json.dumps(target)});</script></head>'
        f'<body>Redirecting to <a href="{target_attr}">{target_attr}</a>.</body></html>'
    )


def write_redirect_stubs(notes: list[Note]) -> None:
    for note in notes:
        target_path = OUT / note.rel_path.with_suffix(".html")
        if target_path.exists():
            continue
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(redirect_html(locale_url(note, DEFAULT_LOCALE)), encoding="utf-8")


ICON_PATHS = {
    "arrow": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "chip": '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
    "cpu": '<rect x="7" y="7" width="10" height="10" rx="1"/><rect x="10" y="10" width="4" height="4"/><path d="M10 2v2M14 2v2M10 20v2M14 20v2M2 10h2M2 14h2M20 10h2M20 14h2"/>',
    "braces": '<path d="M7 3a2 2 0 0 0-2 2v4a2 2 0 0 1-2 2 2 2 0 0 1 2 2v4a2 2 0 0 0 2 2"/><path d="M17 3a2 2 0 0 1 2 2v4a2 2 0 0 0 2 2 2 2 0 0 1-2 2v4a2 2 0 0 1-2 2"/>',
    "memory": '<rect x="2" y="7" width="20" height="10" rx="1"/><path d="M6 7v10M10 7v10M14 7v10M18 7v10"/><path d="M5 21v-2M9 21v-2M13 21v-2M17 21v-2"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "disk": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/><path d="M12 3a9 9 0 0 1 8 5"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-4.5-4.5L7 20"/>',
    "scale": '<path d="M12 3v18"/><path d="M8 21h8"/><line x1="4" y1="7" x2="20" y2="7"/><path d="M4 7l-2 6h4z"/><path d="M20 7l-2 6h4z"/>',
    "chevron": '<polyline points="6 9 12 15 18 9"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5"/><path d="M3 12c0 1.7 4 3 9 3s9-1.3 9-3"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
    "gauge": '<path d="M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"/><path d="M12 12l4-4"/><path d="M7.5 15.5h9"/>',
    "github": '<path fill="currentColor" stroke="none" d="M12 .5C5.7.5.7 5.6.7 12c0 5.1 3.3 9.4 7.9 10.9.6.1.8-.3.8-.6v-2c-3.2.7-3.9-1.4-3.9-1.4-.5-1.3-1.3-1.7-1.3-1.7-1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.7 1.3 3.4 1 .1-.8.4-1.3.7-1.6-2.6-.3-5.2-1.3-5.2-5.7 0-1.3.5-2.3 1.2-3.1-.1-.3-.5-1.5.1-3.1 0 0 1-.3 3.2 1.2a11 11 0 0 1 5.8 0c2.2-1.5 3.2-1.2 3.2-1.2.6 1.6.2 2.8.1 3.1.7.8 1.2 1.8 1.2 3.1 0 4.4-2.7 5.4-5.3 5.7.4.4.8 1.1.8 2.1v3.1c0 .3.2.7.8.6 4.6-1.5 7.9-5.8 7.9-10.9C23.3 5.6 18.3.5 12 .5z"/>',
    "home": '<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18"/><path d="M9 21V9"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "message": '<path d="M21 15a4 4 0 0 1-4 4H7l-4 4V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4z"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/>',
    "nodes": '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="7" r="3"/><circle cx="12" cy="18" r="3"/><path d="M8.6 7.4 15.4 6.6M7.5 8.5 10.5 15.5M16.5 9.5 13.5 15.5"/>',
    "playbook": '<path d="M8 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h3"/><path d="M16 3h3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-3"/><path d="m10 8 4 4-4 4"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "spark": '<path d="M13 2 3 14h7l-1 8 10-12h-7z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M6.3 17.7l-1.4 1.4M19.1 4.9l-1.4 1.4"/>',
    "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>',
    "workflow": '<rect x="3" y="4" width="6" height="6" rx="1"/><rect x="15" y="14" width="6" height="6" rx="1"/><path d="M9 7h3a3 3 0 0 1 3 3v4"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-8 8l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 8-8z"/>',
    "plug": '<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v4a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8z"/>',
    "handshake": '<path d="M11 17 5.8 11.8a3.3 3.3 0 0 1 0-4.6 3.3 3.3 0 0 1 4.6 0L12 8.6"/><path d="M13 17l5.2-5.2a3.3 3.3 0 0 0 0-4.6 3.3 3.3 0 0 0-4.6 0L12 8.6"/><path d="m9.5 13.5 2 2"/><path d="m14.5 13.5-2 2"/>',
    "broadcast": '<path d="M12 2v4"/><path d="M5.5 10a6.5 6.5 0 0 1 13 0"/><path d="M2 10a10 10 0 0 1 20 0"/><circle cx="12" cy="17" r="2.2"/>',
    "pulse": '<path d="M2 15h4v-6h3v9h3v-12h3v6h3v-4h4"/>',
    "root": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M12 7.5v4M12 11.5 5 16.5M12 11.5l7 5"/>',
    "block": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M8 8h8M8 12h5M8 16h8"/><circle cx="18" cy="6" r="1"/>',
    "evm": '<path d="M5 4h14v16H5z"/><path d="m9 8-2 4 2 4M15 8l2 4-2 4M11 17l2-10"/>',
    "signature": '<path d="M3 18c3-7 5-11 7-11 3 0-1 9 2 9 2 0 3-5 5-5 1.5 0-.5 5 1.5 5H21"/><path d="M4 21h16"/>',
    "wallet": '<path d="M4 6h15a2 2 0 0 1 2 2v11H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h12"/><path d="M16 11h5v5h-5a2.5 2.5 0 0 1 0-5z"/>',
    "governance": '<path d="M3 9h18M5 9v9M9 9v9M15 9v9M19 9v9M3 20h18M12 3l9 4H3z"/>',
    "amm": '<path d="M4 17c3-8 6-10 8-5s5 3 8-5"/><circle cx="4" cy="17" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="20" cy="7" r="2"/>',
    "lending": '<circle cx="8" cy="8" r="5"/><circle cx="16" cy="16" r="5"/><path d="M8 5v6M6 7h3M16 13v6M14 15h3"/>',
    "vault": '<rect x="3" y="5" width="18" height="16" rx="2"/><circle cx="12" cy="13" r="4"/><path d="M12 9v8M8 13h8M7 5V3h10v2"/>',
    "oracle": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2M5 5l2 2M19 5l-2 2"/><circle cx="12" cy="12" r="1"/>',
    "auction": '<path d="m5 13 6-6 4 4-6 6zM13 5l4 4M3 21h10M16 14l5 5"/>',
    "rollup": '<rect x="4" y="14" width="16" height="6" rx="1"/><rect x="6" y="8" width="12" height="5" rx="1"/><rect x="8" y="3" width="8" height="4" rx="1"/>',
    "bridge": '<path d="M3 19h18M5 19v-6M19 19v-6M5 13c3-6 11-6 14 0M8 13v6M16 13v6"/>',
    "proof": '<path d="M12 2 4 6v6c0 5 3.5 8 8 10 4.5-2 8-5 8-10V6z"/><path d="m8 12 2.5 2.5L16 9"/>',
    "monitor": '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M6 11h3l2-4 3 7 2-3h2"/>',
}


def icon_svg(name: str, cls: str = "") -> str:
    class_attr = f' class="{html.escape(cls)}"' if cls else ""
    paths = ICON_PATHS.get(name, ICON_PATHS["file"])
    fill = ' fill="none"'
    if name == "github":
        fill = ""
    return f'<svg{class_attr} viewBox="0 0 24 24"{fill} stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'


def build_locale(notes: list[Note], tree: dict[str, dict[str, list[Note]]], by_slug: dict[str, list[Note]], by_path: dict[str, Note]) -> tuple[int, int, list[dict]]:
    pages = 0
    unresolved = 0
    search_entries: list[dict] = []
    for base_note in notes:
        note, fallback = localized_note(base_note)
        rewritten = rewrite_links(note.body_md, note, by_slug, by_path)
        unresolved += rewritten.count("unresolved-link")
        body = md_to_html(rewritten)
        if fallback and CURRENT_LOCALE != DEFAULT_LOCALE:
            body = f'<div class="translation-pending" role="note">{html.escape(t("translation_pending"))}</div>\n' + body
        sidebar = render_sidebar(tree, note)
        page = render_page(note, body, sidebar, tree, notes)
        note.out_path.parent.mkdir(parents=True, exist_ok=True)
        note.out_path.write_text(page, encoding="utf-8")
        slug = branch_slug(note)
        search_entries.append(
            {
                "title": note.title,
                "url": note.url,
                "section": note.section,
                "branch": branch_label(slug) if slug else t("bc_ai"),
                "group": group_label(branch_group(slug)) if slug else t("reference_system"),
                "kind": page_kind(note),
                "tags": note.tags,
                "description": note_description(note),
                "keywords": page_keywords(note),
                "text": strip_html(body)[:2200],
                "content_language": note.content_locale,
                "translation_status": "fallback" if fallback else "native",
            }
        )
        pages += 1

    home = Note(
        section="", rel_path=Path("index.md"), title=t("home_title"), slug="index",
        body_md="", frontmatter={}, source_path=None, content_locale=CURRENT_LOCALE,
    )
    home_body = build_home(tree, notes)
    sidebar = render_sidebar(tree, home)
    home.out_path.parent.mkdir(parents=True, exist_ok=True)
    home.out_path.write_text(render_page(home, home_body, sidebar, tree, notes), encoding="utf-8")
    (loc_root() / "search.json").write_text(json.dumps(search_entries, ensure_ascii=False), encoding="utf-8")
    return pages + 1, unresolved, search_entries


ASSET_VER = "0"


def validate_taxonomy(notes: list[Note]) -> int:
    """Reject structural drift before replacing the generated site."""
    errors: list[str] = []
    required_frontmatter = {"title", "description", "tags", "order", "updated", "featured", "draft"}
    required_root_slugs = {
        "index", "start-here", "must-know", "standards-registry",
        "networks-registry", "tools-registry", "statecraft-roadmap",
        "phase-00-orientation", "phase-01-ledger-and-execution",
        "phase-02-standards-identity-and-authority",
        "phase-03-correctness-and-adversarial-engineering",
        "phase-04-on-chain-markets-and-finance",
        "phase-05-execution-markets-and-scaling",
        "phase-06-proofs-and-privacy", "phase-always-on",
    }

    if set(BRANCHES_ES) != set(BRANCHES):
        missing = sorted(set(BRANCHES) - set(BRANCHES_ES))
        extra = sorted(set(BRANCHES_ES) - set(BRANCHES))
        errors.append(f"BRANCHES_ES parity failure (missing={missing}, extra={extra})")
    for slug, meta in BRANCHES.items():
        if meta.get("group") not in PHASE_KEYS:
            errors.append(f"branch '{slug}' has group '{meta.get('group')}' with no matching phase")
        planned = meta.get("planned_notes")
        if not isinstance(planned, int) or not 6 <= planned <= 10:
            errors.append(f"branch '{slug}' planned_notes must be an integer from 6 to 10")
    content_branches = {branch_slug(n) for n in notes if branch_slug(n)}
    for slug in sorted(content_branches):
        if slug not in BRANCHES:
            errors.append(f"content folder '{SECTION}/{slug}/' has no BRANCHES entry")
    for slug in BRANCHES:
        if slug not in content_branches:
            errors.append(f"branch '{slug}' is configured but has no content")
        indexes = [note for note in notes if branch_slug(note) == slug and note.rel_path.name == "index.md"]
        if len(indexes) != 1:
            errors.append(f"branch '{slug}' must have exactly one index.md (found {len(indexes)})")
        else:
            index_note = indexes[0]
            headings = {heading.strip().lower() for heading in re.findall(r"(?m)^##\s+(.+?)\s*$", index_note.body_md)}
            required_headings = {
                "introduction", "why it matters", "mental model",
                "questions this branch answers", "scope", "out of scope",
                "dependencies", "candidate note roadmap", "future project",
                "initial invariants", "initial threat model", "primary sources",
            }
            missing_headings = required_headings - headings
            if missing_headings:
                errors.append(f"branch '{slug}' index missing headings {sorted(missing_headings)}")
            roadmap_match = re.search(
                r"(?ims)^##\s+Candidate Note Roadmap\s*$\n(.*?)(?=^##\s+|\Z)",
                index_note.body_md,
            )
            if not roadmap_match:
                errors.append(f"branch '{slug}' index has no candidate roadmap block")
            else:
                roadmap = roadmap_match.group(1)
                candidates = re.findall(r"(?m)^-\s+`([^`]+)`\s+—\s+", roadmap)
                planned = int(meta.get("planned_notes", 0))
                if len(candidates) != planned:
                    errors.append(f"branch '{slug}' roadmap must contain exactly {planned} candidate notes (found {len(candidates)})")
                if len(candidates) != len(set(candidates)):
                    errors.append(f"branch '{slug}' roadmap contains duplicate candidate slugs")
                if "[[" in roadmap:
                    errors.append(f"branch '{slug}' roadmap must not wikilink unimplemented candidate notes")
            if not re.search(r"(?i)\*\*Connects to:\*\*", index_note.body_md):
                errors.append(f"branch '{slug}' index is missing an explicit Connects to line")

    section_root = [note for note in notes if note.section == SECTION and len(note.rel_path.parts) == 2]
    root_slugs = {note.slug for note in section_root}
    if root_slugs != required_root_slugs:
        errors.append(
            f"root orientation set mismatch (missing={sorted(required_root_slugs - root_slugs)}, "
            f"extra={sorted(root_slugs - required_root_slugs)})"
        )
    for phase in PHASES:
        expected = Path(str(phase["href"])).with_suffix(".md")
        if not any(note.rel_path == expected for note in notes):
            errors.append(f"phase target is missing: {expected}")
        for key in (f'tag_{phase["key"]}', f'intent_{phase["key"]}'):
            for loc in LOCALES:
                if not UI_STRINGS.get(loc, {}).get(key):
                    errors.append(f"UI string '{key}' missing for locale '{loc}'")

    if tuple(step["version"] for step in SPINE_ROADMAP) != tuple(f"v{i}" for i in range(12)):
        errors.append("SPINE_ROADMAP must contain exactly v0 through v11 in order")
    for slug in SPINE_BRANCHES:
        if slug not in BRANCHES:
            errors.append(f"unknown SPINE_BRANCHES slug: {slug}")
    for step in SPINE_ROADMAP:
        for slug in step["branches"]:
            if slug not in BRANCHES:
                errors.append(f"roadmap {step['version']} references unknown branch: {slug}")

    featured = 0
    for note in notes:
        missing = required_frontmatter - set(note.frontmatter)
        if missing:
            errors.append(f"{note.source_path}: missing frontmatter keys {sorted(missing)}")
        h1 = title_from_markdown(note.body_md, "")
        if not h1:
            errors.append(f"{note.source_path}: missing H1")
        elif h1 != note.title:
            errors.append(f"{note.source_path}: H1 '{h1}' does not match title '{note.title}'")
        if not isinstance(note.frontmatter.get("description"), str) or not str(note.frontmatter.get("description", "")).strip():
            errors.append(f"{note.source_path}: description must be non-empty")
        if not isinstance(note.frontmatter.get("tags"), list) or not note.frontmatter.get("tags"):
            errors.append(f"{note.source_path}: tags must be a non-empty list")
        if not str(note.frontmatter.get("order", "")).isdigit():
            errors.append(f"{note.source_path}: order must be a non-negative integer")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(note.frontmatter.get("updated", ""))):
            errors.append(f"{note.source_path}: updated must be YYYY-MM-DD")
        for boolean_key in ("featured", "draft"):
            if not isinstance(note.frontmatter.get(boolean_key), bool):
                errors.append(f"{note.source_path}: {boolean_key} must be an explicit boolean")
        if note.frontmatter.get("featured") is True:
            featured += 1
    if featured > 1:
        errors.append(f"at most one page may be featured (found {featured})")

    canonical_paths = {note.rel_path for note in notes}
    for loc in LOCALES:
        if loc == DEFAULT_LOCALE:
            continue
        overlay_root = CONTENT_ROOT / loc / SECTION
        for overlay in sorted(overlay_root.rglob("*.md")) if overlay_root.exists() else []:
            rel = overlay.relative_to(CONTENT_ROOT / loc)
            if rel not in canonical_paths:
                errors.append(f"orphan translation overlay: {overlay}")
            fm, body = parse_frontmatter(overlay.read_text(encoding="utf-8"))
            if str(fm.get("translation", "")).strip().lower() != "stale":
                missing = required_frontmatter - set(fm)
                if missing:
                    errors.append(f"{overlay}: missing frontmatter keys {sorted(missing)}")
                if not body.strip():
                    errors.append(f"{overlay}: non-stale overlay has no body")
                overlay_title = str(fm.get("title", "")).strip()
                overlay_h1 = title_from_markdown(body, "")
                if not overlay_h1:
                    errors.append(f"{overlay}: missing H1")
                elif overlay_h1 != overlay_title:
                    errors.append(f"{overlay}: H1 '{overlay_h1}' does not match title '{overlay_title}'")
                if not isinstance(fm.get("tags"), list) or not fm.get("tags"):
                    errors.append(f"{overlay}: tags must be a non-empty list")
                if not str(fm.get("order", "")).isdigit():
                    errors.append(f"{overlay}: order must be a non-negative integer")
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(fm.get("updated", ""))):
                    errors.append(f"{overlay}: updated must be YYYY-MM-DD")
                for boolean_key in ("featured", "draft"):
                    if not isinstance(fm.get(boolean_key), bool):
                        errors.append(f"{overlay}: {boolean_key} must be an explicit boolean")

    for message in errors:
        print(f"[error] {message}", file=sys.stderr)
    return len(errors)


def main() -> int:
    global ASSET_VER, CURRENT_LOCALE
    ASSET_VER = compute_asset_version()
    notes = load_notes()
    if not notes:
        print("[error] loaded 0 notes; refusing to clear site/.", file=sys.stderr)
        return 1
    taxonomy_errors = validate_taxonomy(notes)
    if taxonomy_errors:
        print(f"[error] taxonomy validation failed with {taxonomy_errors} error(s); site/ was not replaced.", file=sys.stderr)
        return 1
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True, exist_ok=True)

    by_slug, by_path = build_slug_index(notes)
    tree = build_sidebar_tree(notes)
    total_pages = 0
    total_unresolved = 0
    for loc in LOCALES:
        CURRENT_LOCALE = loc
        pages, unresolved, _ = build_locale(notes, tree, by_slug, by_path)
        total_pages += pages
        total_unresolved += unresolved

    CURRENT_LOCALE = DEFAULT_LOCALE
    copy_static_assets()
    write_manifest()
    write_sitemap(notes)
    write_robots()
    write_language_landing()
    write_redirect_stubs(notes)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    atomic_count = sum(
        1 for note in notes
        if len(note.rel_path.parts) == 3 and note.rel_path.name != "index.md"
    )
    planned_candidates = sum(int(meta.get("planned_notes", 0)) for meta in BRANCHES.values())
    fallback_count = sum(1 for note in notes for loc in LOCALES if loc != DEFAULT_LOCALE and not has_real_translation(note, loc))
    print(
        f"Built {total_pages} localized pages from {len(notes)} canonical pages into {OUT} "
        f"(atomic notes: {atomic_count}, planned candidates: {planned_candidates}, "
        f"translation fallbacks: {fallback_count}, unresolved links: {total_unresolved})."
    )
    if total_unresolved:
        print("[error] unresolved internal links are a hard build failure.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
