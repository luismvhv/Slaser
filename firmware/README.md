# Firmware

Marlin 2.1.x propio para la Ender 3 S1 Pro (STM32F401, placa V24S1-301F4), a partir del fork con pantalla táctil de synman. Detalle y motivos en el informe de hardware: https://claude.ai/artifact/MgM6Bv3QGcxuXXBGwEXGu9

Cambios previstos (se aplican en un fork aparte del firmware; aquí se guardan como referencia):

| Archivo | Cambio |
| --- | --- |
| `Configuration_adv.h` | `LASER_FEATURE`, `SPINDLE_LASER_USE_PWM`, `SPINDLE_LASER_ACTIVE_STATE HIGH`, `SPINDLE_LASER_FREQUENCY 1000`, `CUTTER_POWER_UNIT PWM255`, `LASER_SAFETY_TIMEOUT_MS 1000`, `AIR_ASSIST` (`AIR_ASSIST_PIN PB12`, `AIR_ASSIST_ACTIVE HIGH`) |
| `pins_CREALITY_V24S1_301.h` | En el bloque `HAS_CUTTER`: `SPINDLE_LASER_PWM_PIN PC6`, `SPINDLE_LASER_ENA_PIN PB2`; **no** anular `FAN0_PIN` ni usar PC0 |

Pines en el conector J704 (EXP3): 1 = PC6, 2 = PB2, 9 = GND, 10 = 5 V. Comprobar el pin 1 con polímetro antes de conectar.

No se flashea nada sin la checklist de la fase 2 del informe.
