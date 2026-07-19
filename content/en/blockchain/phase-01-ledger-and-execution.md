---
title: Phase 01 — Ledger and Execution
description: Follow state from consensus history through EVM execution into explicit Solidity state machines.
tags: [phase, ledger, evm]
order: 11
updated: 2026-07-18
featured: false
draft: false
---
# Phase 01 — Ledger and Execution

This phase builds the machine model: [[blockchain/blockchain-state-consensus-and-finality/index|state and finality]], [[blockchain/evm-execution-gas-and-storage/index|EVM execution]], then [[blockchain/solidity-and-contract-architecture/index|contract architecture]].

Exit condition: given a transaction, you can trace authorization, calldata, calls, gas, storage changes, logs, revert behavior, block inclusion, possible reorg, and the exact finality claim exposed to a user.
