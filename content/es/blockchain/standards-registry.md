---
title: Registro de estándares
description: Registro mínimo de estándares que sostienen el plan y deben revalidarse antes de implementar.
tags: [registro, estándares, eip]
order: 3
updated: 2026-07-18
featured: false
draft: false
---
# Registro de estándares

| Estándar | Rol en el recorrido | Revalidar |
|---|---|---|
| ERC-20 / ERC-721 / ERC-1155 | Activos fungibles, NFT y multi-token | returns opcionales, callbacks, approvals y desvíos reales |
| EIP-712 / ERC-1271 / ERC-2612 | Firmas tipadas, firmas de contratos y permit | dominio, chain, nonce, deadline y revocación |
| ERC-4626 | Vaults con shares y assets | previews, rounding e inflación/donaciones |
| ERC-4337 / EIP-7702 | Smart accounts y delegación | versiones desplegadas, forks, wallets y revocación |
| ERC-1967 / ERC-1822 / ERC-7201 | Proxies, UUPS y storage namespaced | librería, initializers y autorización de upgrade |
| ERC-3643 | Tokens permissioned | identidad, controles y contexto legal |

La fuente de verdad es la especificación vigente junto con la implementación efectivamente fijada. Un número ERC/EIP no es un sello de seguridad. Las fuentes están en [SOURCES.md](https://github.com/ldamoredev/blockchain-notes/blob/main/SOURCES.md).
