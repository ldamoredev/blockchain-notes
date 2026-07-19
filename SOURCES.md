# Blockchain Engineering Atlas — Curated Source Registry

Consultation snapshot: **2026-07-18**. Primary sources outrank commentary. Changing sources carry a version or consultation date; historical papers remain valuable but are labeled historical.

## Authority policy

Source labels:

- **SPEC** — normative protocol or standards text.
- **DOCS** — official maintained documentation.
- **IMPLEMENTATION** — canonical source repository or reference implementation.
- **PAPER** — technical paper or whitepaper.
- **CASE STUDY** — official architecture, audit, incident report, or postmortem.
- **RISK REFERENCE** — secondary methodology used for comparison, not specification.

The first bold item under every branch is the backbone. Links are curated for a concrete role; this file is not a bookmark dump. Marketing pages, unsourced tutorials, social posts, token-price material, and copied deployment addresses are excluded.

## Shared versioned toolchain

- **[Solidity 0.8.36 release](https://www.soliditylang.org/blog/2026/07/09/solidity-0.8.36-release-announcement/)** — DOCS, backbone compiler snapshot. It includes two medium-severity fixes; experimental features remain outside normal compatibility guarantees. Consulted 2026-07-18.
- [Solidity documentation](https://docs.soliditylang.org/) — DOCS/SPEC for language, ABI, storage layout, SMTChecker, security considerations, metadata, and compiler behavior. Re-check the exact release documentation before implementation.
- [Solidity known compiler bugs](https://docs.soliditylang.org/en/latest/bugs.html) — DOCS; compiler pinning is incomplete without checking affected bugs.
- **[Foundry releases](https://github.com/foundry-rs/foundry/releases)** — IMPLEMENTATION; stable skeleton snapshot `v1.7.1`, consulted 2026-07-18. Nightlies are not the reproducible baseline.
- [Foundry Book](https://book.getfoundry.sh/) — DOCS for Forge, Cast, Anvil, configuration, testing, scripting, and invariant campaigns.
- **[OpenZeppelin Contracts releases](https://github.com/OpenZeppelin/openzeppelin-contracts/releases)** — IMPLEMENTATION; audited/stable skeleton snapshot `v5.6.1`. `v5.7.0-rc.0` is a pre-release and is not the stable baseline. Consulted 2026-07-18.
- [OpenZeppelin Contracts documentation](https://docs.openzeppelin.com/contracts/) — DOCS for reviewed building blocks and their assumptions. Reuse is not an audit substitute.
- **[viem documentation](https://viem.sh/docs/introduction)** — DOCS; typed Ethereum client contract. Skeleton snapshot `2.55.2` observed from the official repository on 2026-07-18.
- [Ethereum development networks](https://ethereum.org/developers/docs/development-networks/) — DOCS; maintained public testnets and local-network guidance. Consulted 2026-07-18.

## Sources by branch

### 1. `blockchain-state-consensus-and-finality`

- **[Ethereum consensus specifications](https://github.com/ethereum/consensus-specs)** — SPEC/IMPLEMENTATION, backbone for proof of stake, fork choice, checkpoints, and finality.
- [Ethereum execution specifications](https://github.com/ethereum/execution-specs) — SPEC/IMPLEMENTATION for state transitions at the execution layer.
- [Ethereum Yellow Paper](https://ethereum.github.io/yellowpaper/paper.pdf) — SPEC/PAPER, formal historical backbone for the execution-ledger model; confirm post-fork behavior against maintained execution specs.
- [Ethereum data availability documentation](https://ethereum.org/developers/docs/data-availability/) — DOCS for data availability concepts and scaling connections.

### 2. `evm-execution-gas-and-storage`

- **[Ethereum execution specifications](https://github.com/ethereum/execution-specs)** — SPEC, backbone for current transaction and EVM state-transition rules.
- [Ethereum EVM documentation](https://ethereum.org/developers/docs/evm/) — DOCS for the stack machine, memory, storage, transient storage, and the state-transition function.
- [EVM opcode reference in go-ethereum](https://github.com/ethereum/go-ethereum/tree/master/core/vm) — IMPLEMENTATION for a production EVM; source inspection complements, never replaces, the spec.
- [Solidity ABI specification](https://docs.soliditylang.org/en/latest/abi-spec.html) — SPEC for selectors, calldata, encoding, returndata, events, and errors.

### 3. `solidity-and-contract-architecture`

- **[Solidity documentation](https://docs.soliditylang.org/)** — DOCS/SPEC, backbone for modern syntax, type/data-location rules, inheritance, libraries, Yul, metadata, and NatSpec.
- [Solidity security considerations](https://docs.soliditylang.org/en/latest/security-considerations.html) — DOCS for language-level failure patterns and disciplined interaction.
- [OpenZeppelin Contracts](https://github.com/OpenZeppelin/openzeppelin-contracts) — IMPLEMENTATION for composition and interface comparison, pinned to a stable audited tag in future artifacts.
- [EIP-1014: CREATE2](https://eips.ethereum.org/EIPS/eip-1014) — SPEC for deterministic deployment semantics.

### 4. `tokens-signatures-and-contract-standards`

- **[Ethereum Improvement Proposals](https://eips.ethereum.org/)** — SPEC registry, backbone for ERC-20, ERC-721, ERC-1155, ERC-165, ERC-2612, EIP-712, ERC-1271, ERC-4626, ERC-2981, ERC-6909, and ERC-6551 status.
- [EIP-712](https://eips.ethereum.org/EIPS/eip-712) — SPEC for typed structured data and domain separation.
- [ERC-1271](https://eips.ethereum.org/EIPS/eip-1271) — SPEC for contract signature validation.
- [OpenZeppelin token and cryptography modules](https://docs.openzeppelin.com/contracts/) — DOCS/IMPLEMENTATION for behavior comparison and edge-case handling.

### 5. `smart-accounts-and-wallet-ux`

- **[ERC-4337 specification](https://eips.ethereum.org/EIPS/eip-4337)** — SPEC, backbone for `UserOperation`, EntryPoint, bundler, aggregator, and paymaster roles.
- [ERC-4337 documentation](https://docs.erc4337.io/) — DOCS for the operational flow and ecosystem components; verify EntryPoint version.
- [EIP-7702](https://eips.ethereum.org/EIPS/eip-7702) — SPEC for EOA code delegation; compare, do not conflate, with ERC-4337.
- [Safe documentation](https://docs.safe.global/) — DOCS/IMPLEMENTATION case study for multisig and modular smart-account design.

### 6. `access-control-upgrades-and-governance`

- **[OpenZeppelin access control documentation](https://docs.openzeppelin.com/contracts/access-control)** — DOCS/IMPLEMENTATION, backbone for ownership, roles, AccessManager, timelocks, and governance composition.
- [OpenZeppelin upgrades documentation](https://docs.openzeppelin.com/upgrades-plugins/) — DOCS for proxy patterns, storage compatibility, and validation boundaries.
- [ERC-1967](https://eips.ethereum.org/EIPS/eip-1967) and [ERC-1822](https://eips.ethereum.org/EIPS/eip-1822) — SPEC for proxy storage slots and UUPS conventions.
- [OpenZeppelin Governor documentation](https://docs.openzeppelin.com/contracts/governance) — DOCS/IMPLEMENTATION for proposal, voting, quorum, delay, and execution mechanics.

### 7. `testing-fuzzing-and-formal-methods`

- **[Foundry testing documentation](https://book.getfoundry.sh/forge/tests)** — DOCS, backbone for unit, fuzz, fork, and invariant testing.
- [Echidna](https://github.com/crytic/echidna) — IMPLEMENTATION for property-based smart-contract fuzzing.
- [Solidity SMTChecker](https://docs.soliditylang.org/en/latest/smtchecker.html) — DOCS/IMPLEMENTATION for compiler-integrated formal checking.
- [Halmos](https://github.com/a16z/halmos) — IMPLEMENTATION for symbolic execution of Foundry-style tests; pin a maintained revision when used.

### 8. `smart-contract-security-and-exploit-labs`

- **[Solidity security considerations](https://docs.soliditylang.org/en/latest/security-considerations.html)** — DOCS, backbone for language/runtime failure classes.
- [Slither](https://github.com/crytic/slither) — IMPLEMENTATION for static analysis; findings are leads, not proof of safety.
- [OpenZeppelin security advisories](https://github.com/OpenZeppelin/openzeppelin-contracts/security/advisories) — CASE STUDY for primary library incident records.
- Primary protocol postmortems and audit reports are added per lab; secondary exploit summaries may orient research but never authorize technical claims alone.

### 9. `automated-market-makers-and-liquidity`

- **[Uniswap v2 whitepaper](https://uniswap.org/whitepaper.pdf)** — PAPER, backbone for constant-product accounting, fees, LP shares, and oracle design.
- [Uniswap v3 whitepaper](https://uniswap.org/whitepaper-v3.pdf) — PAPER for concentrated liquidity, ticks, and oracle evolution.
- [Uniswap v4 whitepaper](https://app.uniswap.org/whitepaper-v4.pdf) — PAPER for singleton, flash accounting, hooks, and native ETH design.
- [Uniswap protocol implementations](https://github.com/Uniswap) — IMPLEMENTATION for carefully scoped comparisons; do not copy complete production contracts.

### 10. `lending-collateral-and-liquidations`

- **[Aave documentation](https://aave.com/docs/developers/)** — DOCS/IMPLEMENTATION, backbone case study for collateral, health, interest, reserves, and liquidation.
- [Compound III documentation](https://docs.compound.finance/) — DOCS/IMPLEMENTATION contrast for base-asset lending and risk configuration.
- [Aave protocol repositories](https://github.com/aave) — IMPLEMENTATION for exact behavior only when tied to a version and deployment.
- Primary governance parameter documentation is required before discussing live risk settings; the atlas will not copy mutable numbers from articles.

### 11. `vaults-yield-and-tokenized-positions`

- **[ERC-4626](https://eips.ethereum.org/EIPS/eip-4626)** — SPEC, backbone for shares/assets, previews, deposits, mints, withdrawals, and redemptions.
- [OpenZeppelin ERC-4626 documentation](https://docs.openzeppelin.com/contracts/erc4626) — DOCS/IMPLEMENTATION for rounding and inflation-attack defenses.
- Strategy/vault protocols appear only as versioned case studies with primary docs and incident records; no real-yield integration is required.
- Restaking references must separate technical delegation from economic and slashing assumptions.

### 12. `oracles-automation-and-randomness`

- **[Chainlink Data Feeds documentation](https://docs.chain.link/data-feeds)** — DOCS, backbone for feed interfaces, heartbeat/deviation behavior, decimals, and L2 sequencer feeds.
- [Chainlink Automation](https://docs.chain.link/chainlink-automation) — DOCS for conditional off-chain triggering and on-chain execution.
- [Chainlink VRF](https://docs.chain.link/vrf) — DOCS for request/fulfillment and verifiable randomness assumptions.
- [UMA documentation](https://docs.uma.xyz/) — DOCS contrast for optimistic data verification and dispute models.

### 13. `stablecoins-rwas-and-permissioned-assets`

- **[ERC-3643](https://eips.ethereum.org/EIPS/eip-3643)** — SPEC, backbone for permissioned-token identity and transfer-compliance interfaces.
- [ERC-3643 Association documentation](https://docs.erc3643.org/) — DOCS/IMPLEMENTATION for ecosystem architecture; verify claims against the EIP and implementation.
- Stablecoin and RWA case studies require issuer/custodian primary documents, redemption terms, reserve attestations, and official contracts.
- Laws or regulation use primary legal text and qualified commentary; the atlas provides no legal interpretation or compliance claim.

### 14. `mev-mempools-intents-and-auctions`

- **[Flash Boys 2.0](https://arxiv.org/abs/1904.05234)** — PAPER, backbone historical model for transaction-ordering value and DEX front-running.
- [Flashbots documentation](https://docs.flashbots.net/) — DOCS/IMPLEMENTATION for builders, relays, bundles, MEV-Boost, and private transaction flows.
- [CoW Protocol documentation](https://docs.cow.fi/) — DOCS/IMPLEMENTATION case study for signed orders, solvers, batch auctions, and surplus.
- [UniswapX whitepaper](https://uniswap.org/whitepaper-uniswapx.pdf) — PAPER for intent-based execution and fillers; compare mechanisms rather than branding.

### 15. `rollups-data-availability-and-l2`

- **[Ethereum rollup documentation](https://ethereum.org/developers/docs/scaling/)** — DOCS, backbone orientation for L2 settlement and rollup categories.
- [OP Stack specifications](https://specs.optimism.io/) — SPEC/IMPLEMENTATION for derivation, sequencing, deposits, withdrawals, fault proofs, and interoperability.
- [Arbitrum Nitro whitepaper](https://docs.arbitrum.io/nitro-whitepaper.pdf) — PAPER/SPEC for Nitro architecture and fraud-proof execution.
- [EIP-4844](https://eips.ethereum.org/EIPS/eip-4844) — SPEC for blob-carrying transactions and commitments.
- [L2BEAT methodology](https://l2beat.com/scaling/risk) — RISK REFERENCE; useful for comparative risk categories, never a protocol specification.

### 16. `cross-chain-messaging-and-bridges`

- **Official canonical bridge and messenger specifications for the selected L2** — SPEC/IMPLEMENTATION backbone; the exact stack/version is chosen before the lab.
- [OP Stack bridge specifications](https://specs.optimism.io/interop/messaging.html) — SPEC for cross-domain and interoperability messaging where applicable.
- [Chainlink CCIP documentation](https://docs.chain.link/ccip) — DOCS/IMPLEMENTATION case study for an externally operated interoperability network.
- [IBC specifications](https://github.com/cosmos/ibc) — SPEC/IMPLEMENTATION architectural contrast for light-client-oriented interoperability.

### 17. `zero-knowledge-privacy-and-verifiable-compute`

- **[Circom documentation](https://docs.circom.io/)** and [snarkjs](https://github.com/iden3/snarkjs) — DOCS/IMPLEMENTATION, backbone for the first auditable circuit and proof pipeline.
- [Noir documentation](https://noir-lang.org/docs/) — DOCS/IMPLEMENTATION modern contrast for circuit authoring and backend separation.
- Proof-system papers are cited in the atomic notes that derive their claims; names like Groth16, PLONK, and STARK are not interchangeable security guarantees.
- Selected zkVM documentation appears only after the branch establishes fields, constraints, witnesses, public inputs, setup, verification, and under-constraint risk.

### 18. `dapp-clients-indexing-and-protocol-operations`

- **[viem documentation](https://viem.sh/docs/)** — DOCS, backbone for public/wallet/test clients, simulation, signing, receipts, logs, multicall, and typed ABIs.
- [Ethereum JSON-RPC specification](https://ethereum.github.io/execution-apis/api-documentation/) — SPEC for node interfaces and response semantics.
- [The Graph documentation](https://thegraph.com/docs/) — DOCS case study for event-derived state and indexing.
- [Ponder documentation](https://ponder.sh/docs) — DOCS case study for TypeScript indexing; revalidate maintenance and version before selection.
- Contract-verification, monitoring, and alerting sources are selected with the concrete deployment stack; operational correctness requires reconciliation independent of one dashboard vendor.

## Network registry sources

- [Ethereum networks](https://ethereum.org/developers/docs/networks/) — DOCS; Sepolia is the application-development default, Hoodi supports protocol/validator testing, and Holesky is deprecated. Consulted 2026-07-18.
- [Base network information](https://docs.base.org/base-chain/quickstart/connecting-to-base) — DOCS; Base Sepolia chain ID `84532`, official public endpoint is rate-limited and not a production dependency. Consulted 2026-07-18.
- [Optimism documentation](https://docs.optimism.io/) and [Arbitrum chain information](https://docs.arbitrum.io/) — DOCS; exact chain IDs, endpoints, finality, and bridge addresses must be revalidated from the official network pages before use.
- BNB Chain, Polygon, and selected ZK rollups require their official network and deployment registries at implementation time; “EVM-compatible” is not operational equivalence.

## Revalidation schedule

Revalidate before every implementation note and at least quarterly for compiler/tool releases, EIP/ERC status, EntryPoint versions, wallet support, public testnets, L2 upgrades, bridge contracts, oracle feeds, deployment addresses, and proof tooling. Record `Final`, `Draft`, `Experimental`, or `Research`; consultation date; exact version/commit; and whether the source is normative, implementation-specific, or a case study.
