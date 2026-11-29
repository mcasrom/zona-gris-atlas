# Taxonomía GNSS · lectura pública

**Objetivo:** separar el tipo de señal sin convertir una interferencia en un ataque ni atribuir autoría.

| Código | Etiqueta | Qué describe |
|---|---|---|
| `jamming` | Interferencia que bloquea o degrada | La señal se degrada o no está disponible. |
| `spoofing` | Suplantación de señal | Se reciben posiciones o tiempos falsos. |
| `interference` | Interferencia de origen no determinado | Hay afectación, pero la fuente no permite clasificarla mejor. |
| `unclassified` | Tipo no determinado | El registro no contiene información suficiente. |

## Límites

- No mide intensidad, duración ni número de receptores afectados si la fuente no lo dice.
- No identifica emisor, intención ni coordinación.
- No abre GNSS N1 ni una frecuencia publicable.
- La clasificación se deriva del texto disponible y se muestra solo en la ficha del incidente.

## Dónde se ve

La matriz pública expone `gnss_type` y `gnss_label`; la ficha desplegable muestra «Tipo GNSS». La página `/gnss-n0.html` conserva el inventario N0 separado.
