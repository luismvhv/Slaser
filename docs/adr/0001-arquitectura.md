# 0001. Núcleo independiente y plugin fino

Fecha: 2026-12-04 · Estado: aceptada

## Contexto

La API de plugins de OrcaSlicer 2.5 está en alpha y puede cambiar. Rayforge depende de GTK4. Queremos que todo se pueda probar sin abrir Orca.

## Decisión

- `slaser_core` (en `core/`) contiene toda la lógica y no importa nada de Orca ni de GTK.
- `slaser_orca` (en `orca_plugin/`) solo traduce entre Orca y `slaser_core`.
- La CLI `slaser` expone lo mismo que el plugin.

## Consecuencias

- Un cambio de API en Orca solo afecta a `orca_plugin/`.
- Si Orca 2.5 se retrasa, el núcleo funciona como script de posprocesado en la 2.4.2.
- Hace falta decidir cómo se usa Rayforge sin GTK (ADR 0003).
