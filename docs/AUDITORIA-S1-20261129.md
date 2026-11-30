> **Captura posterior (30-nov):** tras la auditoría entraron 2 candidatos automáticos. Estado actual: **23 eventos · 12 documentados · 11 pendientes · 32 enlaces · 10 con coordenadas · 8 categorías**. No se promocionan; siguen como `PENDIENTE`.
>
# Auditoría S1 · 29-nov-2026

**Objetivo:** cerrar la coherencia de la captura y separar candidatos de contexto, política o duplicados antes de ampliar el producto.

## Estado

- Antes: **31 registros · 12 documentados · 19 pendientes · 42 enlaces · 9 con coordenadas**.
- Después de la revisión: **21 registros · 12 documentados · 9 pendientes · 32 enlaces · 9 con coordenadas · 7 categorías**.
- Los 12 documentados conservan su estado. No se promociona ningún candidato a `DOCUMENTADO` en esta auditoría.
- Se mantiene **0 confirmados** y **sin atribución** automática.

## Retirados a cuarentena editorial

| ID | Decisión |
|---|---|
| `AUTO-2329822A287B` | Opinión/análisis de contexto; no es un incidente localizado. |
| `AUTO-56E74C41E4EA` | Política de multas y vigilancia; no es un incidente de infraestructura. |
| `AUTO-CE362877D342` | Despliegue de medios y política fronteriza; no es un incidente. |
| `AUTO-1438A1F1CA1F` | Análisis de políticas de seguimiento de drones; no es un incidente. |
| `AUTO-5FF3172D4047` | Explicador técnico sobre GPS; no es un incidente. |
| `AUTO-D3D3B0E063B2` | Análisis de tácticas insurgentes; no es un incidente localizado. |
| `AUTO-4AAA2ADC0809` | Decisión judicial sobre migración; no es un incidente de infraestructura. |
| `AUTO-F8A738DA640C` | Duplicado de `AUTO-EE0C14EAD850` (mismo episodio). |
| `AUTO-AFC365745412` | Duplicado de `AUTO-EE0C14EAD850` (mismo episodio). |
| `AUTO-60855181046F` | Duplicado de `AUTO-F62F44FA0F26`, que reúne tres fuentes. |

Las decisiones son reversibles y quedan registradas en `data/reviews.json`. La retirada no borra la evidencia original del flujo de captura.

## Pendientes que se conservan

Se mantienen 9 candidatos con una fuente: Reino Unido (pensiones), Pakistán (cable submarino), Arabia Saudí (Jazán y Sharurah), Dubái (disrupción de vuelos), mar del Norte (interferencia GNSS), Suzlon (ciber), EE. UU. (CIA) y Comisión Europea. Siguen como `PENDIENTE`: una fuente no basta para documentar.

## Límites

- Dos eventos conservados siguen siendo agregados o dependen de una fuente única; no se elevan.
- La categoría de Sharurah se conserva tal como llegó y debe revisarse en la próxima ficha; no se corrige por inferencia.
## Comprobación HTTP

- 32 URLs de fuente: **21 responden 200** y **11 responden 403** por bloqueo anti-bot.
- No aparece ningún **404/410** en la muestra; los 403 no se tratan como enlaces muertos sin comprobación en navegador.
- No se ha añadido geolocalización por título: solo se conserva la documentada.

## Reproducir

```bash
/usr/bin/python3 scripts/build_events_data.py \
  --curated data/events/2026-11-06/events.jsonl \
  --auto data/events/auto/events.jsonl \
  --reviews data/reviews.json \
  --out /tmp/zg-events-s1.json
```

Resultado esperado: `21` registros, `12` documentados, `9` pendientes, `32` enlaces, `9` coordenadas y `7` categorías.
