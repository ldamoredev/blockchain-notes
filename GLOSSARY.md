# Blockchain Engineering Atlas — Glossary

This glossary fixes the vocabulary used by the skeleton. English technical terms remain canonical in code, standards, commands, and identifiers; Spanish prose translates the explanation and keeps the English term on first use when ambiguity is likely.

| Term | Working definition | Spanish policy |
|---|---|---|
| account | Addressable state participant: EOA, contract account, or smart account depending on context. | cuenta; name the exact account model |
| block | Ordered package of transactions plus metadata proposed for a chain history. | bloque |
| consensus | Protocol by which participants choose and finalize a valid history. | consenso |
| data availability | Ability of verifiers to obtain the data needed to reconstruct and validate state. | disponibilidad de datos (DA) |
| EVM | Ethereum Virtual Machine execution environment and its fork-specific rules. | keep EVM |
| finality | Strength of the claim that accepted history will not be reverted. | finalidad; qualify probabilistic/economic/protocol finality |
| invariant | Property intended to hold across every allowed state transition. | invariante |
| L1 / L2 | Settlement layer / execution system deriving security or settlement from another layer. | keep L1/L2 |
| MEV | Value extracted or redistributed by transaction inclusion, exclusion, and ordering. | keep MEV; expand on first use |
| nonce | Domain-specific sequence or one-use value used to prevent replay or establish ordering. | keep nonce |
| oracle | Mechanism that brings an asserted external or derived value into protocol logic. | oráculo |
| reorg | Replacement of one accepted chain suffix by another. | reorganización (reorg) |
| rollup | System that executes away from a settlement layer and posts data/commitments/proofs back to it. | rollup |
| sequencer | Actor or mechanism that orders transactions for an execution domain. | secuenciador |
| settlement | Resolution layer whose rules decide which claims or state commitments are accepted. | liquidación; distinguish from financial liquidation |
| slashing | Protocol penalty for attributable validator faults. | penalización/slashing |
| smart contract | Program plus persistent state executed under deterministic chain rules. | contrato inteligente |
| state root | Commitment to a particular version of protocol state. | raíz de estado |
| testnet | Public network intended for testing, with no assumption of stable availability or economic value. | red de pruebas/testnet |
| transaction | Signed or system-originated request that may cause an ordered state transition. | transacción |
| trust boundary | Point where correctness depends on another actor, key, system, data source, or assumption. | límite de confianza |
| validity proof | Proof accepted by a verifier to establish correctness of a claimed computation/state transition. | prueba de validez |

## Translation rules

- Do not translate identifiers, Solidity/TypeScript symbols, EIP/ERC names, CLI commands, or network identifiers.
- Translate prose concepts consistently, then include the English term in parentheses when it improves searchability.
- Never use “confirmed” as a synonym for “finalized”; state the exact confirmation/finality condition.
- Use “liquidation” for collateral seizure/sale and “settlement” for resolution/finality to avoid the Spanish collision around *liquidación*.
- Treat “decentralized,” “secure,” “audited,” and “production-ready” as claims that require explicit evidence, never as decorative adjectives.
