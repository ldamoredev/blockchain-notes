# Blockchain Engineering Atlas — Content Plan

Status: audit-first skeleton, 2026-07-18.

## Vision

This atlas answers one question: **How do engineers design, build, verify, and operate blockchain protocols that hold assets and enforce economic rules under adversarial execution?**

Its throughline is:

```text
ledger and consensus
  → state, transactions, reorgs and finality
  → EVM bytecode, calls, storage and gas
  → Solidity modules and state machines
  → signatures, standards, accounts and authority
  → tests, fuzzing, invariants and exploit labs
  → AMMs, vaults, lending, liquidation and oracles
  → MEV, intents and execution markets
  → L2 execution, data availability and settlement
  → cross-chain messages and recovery
  → zero-knowledge verification and privacy
  → indexing, monitoring, governance and incident response
```

The curriculum is EVM-first because Solidity and EVM networks provide the broadest composable laboratory. It is not Ethereum-only: BNB Chain, Base, Optimism, Arbitrum, Polygon, ZK rollups, Solana, Cosmos/IBC, Bitcoin/UTXO, and appchains appear as focused contrasts when they change the mental model.

## Differentiation and audience

Low-Level Atlas owns the machine and local systems. AI Atlas owns intelligent systems. WebAssembly AI Atlas owns portable execution for AI workloads. Blockchain Engineering Atlas owns shared protocol state, programmable authority, economic state machines, proofs, settlement, and operations under adversarial ordering.

The primary reader is an experienced software engineer comfortable with TypeScript, production systems, APIs, databases, and testing. Prior basic smart-contract experience helps but is not assumed correct. The atlas rebuilds fundamentals before advanced protocol design.

Useful prerequisites:

- Low-Level Atlas I: memory, bytecode, linking, processes, concurrency, and machine models.
- Low-Level Atlas II: building parsers, servers, storage engines, and executable systems from first principles.
- Low-Level Atlas III: protocols, networking, backpressure, and concurrent messaging.
- AI Atlas only where evaluation, monitoring, security, and verifiable-compute comparisons help.

## Fixed technical decisions

- Custom Python static generator, local Markdown, static output, GitHub Pages, EN canonical plus sparse ES overlays.
- Solidity `0.8.36`, Foundry `1.7.1`, OpenZeppelin Contracts `5.6.1` audited/stable, and viem `2.55.2` form the skeleton snapshot consulted 2026-07-18. Re-pin on implementation.
- Forge, Cast, Anvil, and `solc` are primary. Hardhat is comparison-only.
- TypeScript plus viem is the main off-chain path. React plus Vite appears only where a real interface is required.
- Unit, fuzz, invariant, fork, gas, coverage, differential, stateful, symbolic, SMT, model-based, mutation, and failure-injection testing enter progressively.
- Slither, Echidna, SMTChecker, and Halmos or another maintained open-source symbolic tool remain available without paid dependencies.
- Anvil and deterministic simulation first; maintained public testnets second; no real funds, mainnet transactions, seed phrases, or production deployments.
- Every future artifact states: **Educational implementation. Not audited. Not production-ready. Do not use with real funds.**
- Correctness, security, economic safety, operational safety, decentralization, and audit readiness are separate claims.

## Content types

- **Concept notes** establish precise models and vocabulary.
- **Implementation notes** own a runnable artifact and observable state transitions.
- **Protocol design notes** define actors, trust, state machines, invariants, and failure behavior before code.
- **Exploit labs** reproduce one bad assumption, impact, patch, regression, and patch limit locally.
- **Security playbooks** turn repeated checks into review procedures.
- **Operations playbooks** cover manifests, monitors, drills, reconciliation, response, and postmortems.

## Phases and 18 branches

### Phase 00 — Orientation

No branches. Entry pages define prerequisites, trust vocabulary, EVM-first scope, the local/testnet-only boundary, standards/networks/tools registries, and the Statecraft roadmap.

### Phase 01 — Ledger and Execution

1. `blockchain-state-consensus-and-finality`
2. `evm-execution-gas-and-storage`
3. `solidity-and-contract-architecture`

### Phase 02 — Standards, Identity and Authority

4. `tokens-signatures-and-contract-standards`
5. `smart-accounts-and-wallet-ux`
6. `access-control-upgrades-and-governance`

### Phase 03 — Correctness and Adversarial Engineering

7. `testing-fuzzing-and-formal-methods`
8. `smart-contract-security-and-exploit-labs`

### Phase 04 — On-chain Markets and Finance

9. `automated-market-makers-and-liquidity`
10. `lending-collateral-and-liquidations`
11. `vaults-yield-and-tokenized-positions`
12. `oracles-automation-and-randomness`
13. `stablecoins-rwas-and-permissioned-assets`

### Phase 05 — Execution Markets and Scaling

14. `mev-mempools-intents-and-auctions`
15. `rollups-data-availability-and-l2`
16. `cross-chain-messaging-and-bridges`

### Phase 06 — Proofs and Privacy

17. `zero-knowledge-privacy-and-verifiable-compute`

### Phase ★ — Always Active

18. `dapp-clients-indexing-and-protocol-operations`

Testing and operations are active from Statecraft v0, even though they have dedicated branches.

## Candidate note roadmaps

Each branch begins with eight candidate notes. These slugs are planning records, not implemented pages and therefore are not wikilinks.

### 1. Blockchain State, Consensus and Finality

`replicated-state-machine`; `accounts-transactions-and-state-roots`; `blocks-forks-and-reorgs`; `proof-of-stake-and-fork-choice`; `finality-safety-liveness`; `data-availability-and-light-clients`; `censorship-partitions-and-trust`; `evm-utxo-and-ledger-contrasts`.

Project: TypeScript replicated-state-machine simulator. Initial properties: valid blocks apply deterministic transitions; finalized history never changes under the modeled threshold; reorgs roll back derived state explicitly. Threats: equivocation, partitions, censorship, dishonest RPC views, invalid transition acceptance.

### 2. EVM Execution, Gas and Storage

`evm-execution-trace`; `storage-memory-and-calldata`; `bytecode-creation-and-runtime`; `abi-selectors-and-returndata`; `calls-delegatecall-and-staticcall`; `gas-warm-cold-and-refunds`; `logs-reverts-and-custom-errors`; `create2-precompiles-and-fork-availability`.

Project: bytecode and storage-layout laboratory. Initial properties: decoded calldata matches the invoked selector; reverted calls commit no persistent state; delegate calls preserve the documented storage context. Threats: gas griefing, returndata confusion, storage collision, opcode/fork mismatch.

### 3. Solidity and Contract Architecture

`solidity-state-machine-architecture`; `signed-escrow-specification`; `types-data-locations-and-errors`; `interfaces-libraries-and-composition`; `checks-effects-interactions-and-pull-payments`; `storage-layout-and-namespaces`; `factories-clones-and-create2`; `commit-reveal-auction-design`.

Projects: Signed Escrow and Commit-Reveal Auction. Initial properties: terminal states cannot reopen; balances are withdrawable exactly once; reveal cannot precede a valid commit. Threats: reentrancy, forced Ether, timeout races, replay, denial of service, inheritance ambiguity.

### 4. Tokens, Signatures and Contract Standards

`token-standards-as-interfaces`; `eip-712-domain-separation`; `erc-1271-and-contract-signatures`; `erc-2612-permit-and-nonces`; `merkle-distributor-and-bitmaps`; `safe-token-adapters`; `nft-membership-and-interface-detection`; `vesting-and-token-lifecycle`.

Projects: Merkle Distributor, Vesting, permit-enabled asset, tokenized membership, safe token adapter. Properties: claims and permits cannot replay; vesting never releases more than allocated; adapter accounting detects incompatible transfers. Threats: signature malleability, wrong domain/chain, fee-on-transfer, rebasing, false return values, hostile callbacks.

### 5. Smart Accounts and Wallet UX

`eoa-smart-account-trust-boundary`; `erc-4337-useroperation-flow`; `eip-7702-delegation-model`; `eip-1271-validation`; `session-keys-and-spending-limits`; `passkeys-paymasters-and-sponsorship`; `counterfactual-deployment-and-nonces`; `recovery-modules-and-wallet-ux`.

Project: Modular Smart Account. Properties: authority stays inside call, time, asset, and spending scopes; nonces prevent replay; recovery cannot silently bypass policy. Threats: malicious modules, paymaster griefing, bundler censorship, nonce-domain confusion, delegate escalation, compromised guardians.

### 6. Access Control, Upgrades and Governance

`roles-ownership-and-separation-of-duties`; `multisig-and-admin-key-risk`; `timelocks-and-emergency-guardians`; `governance-lifecycle`; `parameter-bounds-and-governance-capture`; `proxy-storage-and-initializers`; `uups-transparent-and-beacon`; `immutable-vs-upgradeable-deployments`.

Project: Governed Treasury. Properties: no proposal executes before authorization and delay; guardians have bounded emergency powers; upgrades preserve declared storage invariants. Threats: key compromise, capture, quorum manipulation, initializer takeover, storage collision, malicious implementation, permanent pause.

### 7. Testing, Fuzzing and Formal Methods

`properties-examples-and-invariants`; `forge-unit-integration-and-fork-tests`; `fuzzing-input-domains-and-assumptions`; `stateful-fuzzing-handlers-and-ghosts`; `economic-invariant-design`; `differential-and-model-based-testing`; `symbolic-execution-smt-and-halmos`; `mutation-gas-coverage-and-failure-injection`.

Project: permanent Statecraft invariant suite. Properties include assets held versus liabilities, sum of balances, share redeemability, AMM reserve bounds, bounded liquidation, timelock delay, signature single-use, and cross-chain at-most-once execution. Threats: vacuous properties, constrained handlers, stale ghosts, model agreement on the same bug, fork nondeterminism.

### 8. Smart Contract Security and Exploit Labs

`reentrancy-and-external-control`; `access-signature-and-initialization-failures`; `arithmetic-rounding-and-accounting-exploits`; `oracle-and-flash-liquidity-manipulation`; `mev-frontrunning-and-denial-of-service`; `delegatecall-storage-and-upgrade-hazards`; `bridge-governance-and-business-logic`; `incident-containment-patches-and-regressions`.

Project: local exploit laboratory. Every lab contains assumption, vulnerable contract, exploit test, impact, fix, regression, and limit. Threats are the curriculum; operational containment and disclosure remain in scope, real theft does not.

### 9. Automated Market Makers and Liquidity

`order-books-vs-automated-market-makers`; `constant-product-invariant`; `liquidity-shares-fees-and-rounding`; `swaps-slippage-and-price-impact`; `arbitrage-twap-and-manipulation`; `flash-callbacks-and-router-boundaries`; `concentrated-liquidity-ticks-and-ranges`; `stable-weighted-hooks-and-fragmentation`.

Project: Constant-Product AMM. Properties: adjusted reserves preserve the product bound; LP claims remain proportional; fees cannot be minted from nothing. Threats: spot manipulation, sandwiching, callback reentrancy, fee rounding, incompatible tokens, router approval abuse.

### 10. Lending, Collateral and Liquidations

`overcollateralized-lending-state-machine`; `utilization-and-interest-indexes`; `collateral-factors-ltv-and-health`; `liquidations-close-factors-and-bonuses`; `bad-debt-insolvency-and-reserves`; `isolated-collateral-debt-ceilings-and-emode`; `oracle-dependency-and-correlated-risk`; `local-liquidator-and-invariant-suite`.

Project: Collateralized Lending Market. Properties: debt and supply indexes are monotonic under positive rates; healthy positions cannot be liquidated; liquidation reduces risk without taking unrelated collateral; insolvency becomes explicit. Threats: oracle manipulation, stale accrual, rounding, correlated collateral, liquidation races, bad debt socialization.

### 11. Vaults, Yield and Tokenized Positions

`erc-4626-shares-assets-and-previews`; `rounding-direction-and-fees`; `donation-and-inflation-attacks`; `strategy-adapters-and-accounting`; `profit-loss-and-locked-profit`; `withdrawal-queues-and-liquidity-mismatch`; `migrations-limits-and-emergency-exits`; `tokenized-positions-restaking-and-slashing`.

Project: ERC-4626 Vault with simulated strategy. Properties: preview and execution respect declared rounding; redeemable claims do not exceed assets; losses remain visible. Threats: donation/inflation, first depositor, loss concealment, strategy insolvency, queue starvation, unsafe migration.

### 12. Oracles, Automation and Randomness

`oracle-problem-and-trust-models`; `push-pull-feeds-and-medianization`; `heartbeats-staleness-and-normalization`; `deviation-bounds-and-circuit-breakers`; `twap-and-manipulation-cost`; `sequencer-uptime-and-l2-oracles`; `keepers-automation-and-failure-injection`; `verifiable-randomness-and-commit-reveal`.

Projects: Oracle Adapter, fallback router, Verifiable Random Raffle, local automation service. Properties: stale or invalid prices fail closed; decimals normalize once; randomness cannot be chosen after observing outcomes. Threats: stale feeds, correlated fallbacks, sequencer downtime, TWAP manipulation, keeper censorship, callback failure.

### 13. Stablecoins, RWAs and Permissioned Assets

`stablecoin-models-and-peg-mechanics`; `reserves-redemption-and-attestations`; `crypto-collateral-and-liquidation`; `algorithmic-failures-and-reflexivity`; `permissioned-token-identity-and-controls`; `erc-3643-transfer-rules`; `tokenized-rwas-settlement-and-servicing`; `custody-legal-ownership-and-privacy`.

Project: Permissioned Asset Sandbox. Properties: only eligible transfers settle; freeze/recovery powers are explicit; mint/redeem accounting reconciles with the simulated off-chain ledger. Threats: issuer/custodian failure, blacklist abuse, stale identity, legal mismatch, privacy leakage, reserve misstatement. Technical study only; no legal advice.

### 14. MEV, Mempools, Intents and Auctions

`public-mempool-and-ordering`; `proposers-builders-searchers-and-pbs`; `frontrunning-backrunning-and-sandwiches`; `bundles-private-order-flow-and-censorship`; `signed-intents-solvers-and-validity`; `partial-fills-surplus-and-slippage`; `batch-and-uniform-price-auctions`; `encrypted-mempools-and-mev-aware-design`.

Project: Batch Intent Auction. Properties: fills respect signatures, remaining quantity, expiry, and slippage; surplus follows explicit rules; batches conserve assets. Threats: frontrunning, solver censorship/collusion, replay, fill races, hidden order flow, surplus theft.

### 15. Rollups, Data Availability and L2

`rollup-execution-settlement-and-da`; `optimistic-rollups-and-fraud-proofs`; `zk-rollups-and-validity-proofs`; `sequencers-batches-and-state-commitments`; `calldata-blobs-and-data-availability`; `forced-inclusion-withdrawals-and-escape-hatches`; `upgrade-keys-stages-and-decentralization`; `op-stack-arbitrum-zk-and-appchain-contrasts`.

Project: Statecraft on Anvil plus controlled OP Stack and second L2 simulation. Properties: reported status distinguishes unsafe, safe, and finalized; withdrawals honor the relevant proof/challenge model. Threats: sequencer censorship, unavailable data, invalid commitments, upgrade capture, prover failure, bridge delay assumptions.

### 16. Cross-Chain Messaging and Bridges

`bridge-taxonomy-and-trust-models`; `lock-mint-burn-and-liquidity-networks`; `cross-domain-messages-and-nonces`; `replay-idempotency-and-ordering`; `finality-mismatch-reorgs-and-recovery`; `rate-limits-pauses-and-accounting`; `canonical-bridges-ccip-and-ibc`; `bridge-incidents-and-wrapped-asset-risk`.

Project: Cross-Chain State Mirror. Properties: valid messages execute at most once; retries are idempotent; per-chain accounting reconciles; pending/finalized/failed states never collapse. Threats: replay, reorg, validator/admin compromise, inconsistent ordering, liquidity failure, wrapped-asset depeg.

### 17. Zero Knowledge, Privacy and Verifiable Compute

`commitments-merkle-proofs-and-fields`; `arithmetic-circuits-constraints-and-witnesses`; `snarks-starks-and-polynomial-commitments`; `circom-snarkjs-pipeline`; `noir-and-zkvm-contrasts`; `solidity-verifiers-public-inputs-and-gas`; `nullifiers-membership-and-private-eligibility`; `under-constrained-circuits-and-privacy-limits`.

Project: ZK Eligibility Registry. Properties: valid members prove eligibility; invalid witnesses fail; nullifiers prevent reuse; no private attribute becomes a public input accidentally. Threats: under-constraint, trusted setup, verifier mismatch, replay, metadata leakage, incorrect field encoding.

### 18. dApp Clients, Indexing and Protocol Operations

`viem-clients-wallets-and-simulation`; `transaction-receipts-reorgs-and-multicall`; `event-indexing-backfills-and-reconciliation`; `deployment-manifests-and-verification`; `protocol-state-dashboard`; `oracle-governance-and-role-monitors`; `alerting-runbooks-and-incident-drills`; `rpc-redundancy-upgrade-diffs-and-postmortems`.

Project: Protocol Operations Console. Properties: derived state reconciles with canonical logs; backfills and retries are idempotent; reorgs remove invalid derivations; privileged-role drift and stale oracles surface. Threats: malicious/stale RPC, missed logs, chain reorgs, incorrect ABI, alert fatigue, dashboard/frontend deception.

## Dependency graph

```text
blockchain-state-consensus-and-finality
  → evm-execution-gas-and-storage
  → solidity-and-contract-architecture
  → tokens-signatures-and-contract-standards
```

```text
tokens-signatures-and-contract-standards
  → smart-accounts-and-wallet-ux
  → access-control-upgrades-and-governance
```

```text
solidity-and-contract-architecture
  → testing-fuzzing-and-formal-methods
  → smart-contract-security-and-exploit-labs
```

```text
AMM + vault + oracle → lending and liquidations
L2 fundamentals → cross-chain messaging
Merkle proofs + signatures → zero knowledge
```

Operations and testing cut across every arrow from v0.

## Statecraft Protocol roadmap v0–v11

| Milestone | Core contracts/modules | Branches | New invariant | New threat surface | Expected artifact |
|---|---|---|---|---|---|
| v0 State, signatures and escrow | `Escrow`, signed orders, pull payments | Solidity, standards, testing, operations | order executes at most once | replay, reentrancy, stuck funds | Signed Escrow + auction specs |
| v1 Asset layer | asset registry, educational token, vesting, claims | standards | accounted supply is conserved | hostile token semantics | Merkle Distributor + adapter |
| v2 Programmable account | account, validator, session policy, recovery | smart accounts, standards | delegated authority stays bounded | module/paymaster/recovery capture | Modular Smart Account |
| v3 Authority and governance | roles, treasury, timelock, guardian, proxy lab | governance | no early or unauthorized execution | admin compromise, collision, capture | Governed Treasury + immutable twin |
| v4 AMM | factory, pool, LP shares, minimal router, TWAP | AMM, oracle | adjusted reserve product bound | manipulation, sandwich, callbacks | Constant-Product AMM |
| v5 Vault | ERC-4626-like vault, strategy adapter | vault, testing | redeemable shares map to assets | donation, rounding, strategy loss | Tokenized Vault |
| v6 Lending | market, indexes, risk engine, liquidator | lending, oracle, vault | healthy positions resist liquidation | oracle/rate/bad-debt failures | Lending Market + local liquidator |
| v7 Oracle and automation | feed adapters, router, breakers, keeper | oracle, operations | unsafe prices fail closed | stale/correlated feeds, downtime | failure simulator + raffle |
| v8 Intent execution | intent book, solver, batch settlement | MEV, standards | fills obey authorization and limits | ordering, censorship, surplus theft | Batch Intent Auction |
| v9 L2 and cross-chain | per-chain registry, messenger adapters, mirror | rollups, bridges | message changes destination once | finality mismatch, bridge/admin failure | multi-chain State Mirror |
| v10 Zero knowledge | root registry, verifier, nullifier set | ZK, standards | eligibility proof cannot replay | under-constraint, setup, leakage | ZK Eligibility Registry |
| v11 Production operations | manifests, indexer, monitors, runbooks | operations, testing | derived state reconciles on-chain | RPC/reorg/alert/privilege drift | Operations Console + incident drill |

The architecture favors small modules, explicit interfaces, minimal dependencies, visible privileges, and controlled composition. A universal router is not the center of the design.

## Network, deployment, and version policy

- Local Anvil is the default. Forks are read-only laboratories with deterministic block pins.
- Public networks require an official network registry check on the day of use. The 2026-07-18 snapshot recognizes Sepolia for Ethereum application development and Hoodi for protocol/validator testing; Holesky is deprecated.
- L2 labs may use maintained Sepolia-coupled testnets or local stacks. Record chain ID, parent chain, RPC source, explorer, finality model, sequencer assumptions, bridge model, and official documentation date.
- BNB Chain appears as a compatibility lab covering chain ID, block timing, finality, gas, RPC, explorer, precompiles, deployment, governance, and infrastructure assumptions.
- No deployment address enters the atlas without an official source and consultation date.
- Every future deployment emits a manifest with chain ID, compiler/settings, source commit, artifact hashes, constructor/initializer data, linked libraries, deployer role, verification result, proxy/implementation/admin relationships, and timestamps.
- Every experimental technology is labeled and dated. Draft proposals never masquerade as active standards.

## Incident lab and security policy

Every exploit lab is local-only, names the wrong assumption, proves impact, patches the narrow bug, adds a regression, and explains what the patch still does not guarantee. No exploit tutorial targets live funds or real users. Incident playbooks include detection, containment, pause decision, communication boundary, evidence preservation, recovery, unpause criteria, and postmortem.

## Recommended writing order

The first six atomic notes are fixed:

1. `replicated-state-machine` — establishes the state-transition model before network or contract details.
2. `accounts-transactions-and-state-roots` — grounds the objects being transformed and committed.
3. `evm-execution-trace` — follows one transaction through deterministic execution.
4. `storage-memory-and-calldata` — separates persistent state from per-call data and temporary execution memory.
5. `solidity-state-machine-architecture` — maps the mechanism into explicit contract transitions and module boundaries.
6. `signed-escrow-specification` — applies the stack to the first adversarial asset-holding protocol before implementation.

This order moves from replicated semantics to committed state, then execution mechanics, data locations, architecture, and finally a protocol specification whose invariants can be tested.

## Progress checklist

- [x] Audit all five prior Atlas repositories and published WASM home.
- [x] Select the WASM generator and validation model as the mature base.
- [x] Define State & Settlement identity and semantic palette.
- [x] Configure eight phases, 18 branches, and Spanish metadata.
- [x] Plan 144 candidate notes and 13 intermediate projects.
- [x] Define Statecraft v0–v11, modules, branches, invariants, threats, and artifacts.
- [x] Create orientation, registries, source policy, glossary, and agent rules.
- [x] Preserve EN canonical plus sparse ES fallback behavior.
- [ ] Implement atomic notes or protocol code — explicitly outside this pass.
