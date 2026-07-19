---
title: Roadmap Statecraft
description: Columna acumulativa v0-v11 que conecta especificaciones, contratos, tests adversariales, interfaces y operaciones.
tags: [statecraft, roadmap, proyectos]
order: 6
updated: 2026-07-18
featured: false
draft: false
---
# Roadmap Statecraft

Statecraft es un laboratorio acumulativo, no una gran aplicación productiva. Cada versión agrega un módulo acotado y debe preservar o revisar explícitamente los invariantes y el threat model del sistema.

| Versión | Incremento | Gate de evidencia |
|---|---|---|
| v0 | Simulador de transiciones y convenciones | replay determinista, manifests y plantillas |
| v1 | Escrow firmado | máquina de estados, timeouts y replay |
| v2 | Token, firmas, distributor y vesting | conservación de supply, claims y nonces |
| v3 | Smart account | scopes, módulos, sesiones y recovery |
| v4 | Treasury, timelock y upgrades | roles, delay, storage y rollback |
| v5 | AMM | invariantes contables y manipulación |
| v6 | Vault y lending | shares, debt, oracle y liquidación |
| v7 | Oracle, automatización y randomness | staleness, downtime y callbacks |
| v8 | Subasta de intents | firmas, fills, conservación y ordering |
| v9 | L2 y state mirror cross-chain | finality, replay, reorg y retry |
| v10 | Elegibilidad ZK | witnesses inválidos, nullifiers y privacidad |
| v11 | Consola operativa | reconciliación, monitores, runbooks y postmortem |

Avanzar de versión exige evidencia, no cantidad de features. Todo incremento es educativo, no auditado y no productivo.
