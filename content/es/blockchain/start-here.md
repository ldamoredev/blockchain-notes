---
title: Empezar acá
description: Alcance, prerrequisitos, método de trabajo y recorrido seguro por el Atlas de Ingeniería Blockchain.
tags: [orientación, prerrequisitos, seguridad]
order: 1
updated: 2026-07-18
featured: false
draft: false
---
# Empezar acá

Este Atlas está pensado para personas con experiencia en software que quieran razonar sobre protocolos blockchain como máquinas de estado replicadas con activos, autoridad y ordenamiento adversarial, no como productos de inversión. El laboratorio principal es Solidity sobre EVM; otros modelos aparecen cuando la comparación cambia una decisión de ingeniería.

## Método de trabajo

1. Leer la fase y los índices de sus ramas.
2. Antes de implementar, escribir actores, confianza, transiciones, invariantes, amenazas y recuperación.
3. Construir primero en Anvil con cuentas deterministas y claves descartables.
4. Agregar tests de ejemplo, fuzz, invariantes, fallas y adversarios según el riesgo.
5. Usar una testnet pública mantenida sólo cuando la evidencia local sea reproducible.
6. Registrar deployment, verificación de código, roles, parámetros, supuestos RPC y contención.

## Límite de seguridad

Todo código futuro será educativo y no auditado. Nunca pegues una seed phrase, uses credenciales productivas, operes con fondos reales o trates una suite verde como una auditoría. Los exploit labs viven en entornos locales o fixtures creados para ese fin.

Siguiente: [[blockchain/must-know|Lo imprescindible]] y [[blockchain/phase-00-orientation|Fase 00]].
