# Auditoría de aeropuertos · 30-nov-2026

**Estado:** interno. Primer paso del sprint S2. No se publica informe ni se modifica la baseline congelada.

## Base

- `airports.csv`: **65 eventos**, 24 meses (2024-11 → 2026-11).
- `airports-reviewed.csv`: **69 registros**, 4 posteriores a la congelación v1.7.
- Baseline v1.7: **65 eventos**, 63 corroborados, 2 documentados; 53 grupos de fuente.
- Todos los eventos de la base son de tipo `news`; no hay fuente primaria institucional en la serie.

## Tipos

| Tipo actual | Eventos | Lectura |
|---|---:|---|
| `drone` | 29 | Actividad de drones. |
| `bomb` | 15 | Amenaza/artefacto. |
| `bomb_threat` | 14 | Amenaza de bomba. |
| `evacuation` | 7 | **Respuesta**, no causa del incidente. |

**Problema:** `bomb` y `bomb_threat` son la misma familia operativa; `evacuation` es una consecuencia. La serie mezcla **causa** y **respuesta**. Antes de un informe hay que separar:

- causa: dron, amenaza de bomba, seguridad aeroportuaria;
- respuesta: evacuación, cierre, cancelación;
- consecuencia: daños, heridos, interrupción.

No hay duplicados exactos por `(fecha, aeropuerto, tipo)`, pero la reclasificación puede agrupar episodios que hoy parecen independientes.

## Geografía

- **60 de 65** registros no tienen país.
- Solo hay país en 5: Jordania/Jersey, Alemania, Arabia Saudí, Israel, Dinamarca, Chequia, Italia y Francia (según la base; algunos campos no están normalizados).
- Los aeropuertos más repetidos: Moscú (4), Bruselas (4), JFK, Jersey, Vilnius y Ben Gurion (3 cada uno).

**Consecuencia:** la base sirve para contar episodios documentados, no para comparar países ni regiones. Completar país desde el aeropuerto es una tarea de metadatos, no de atribución.

## Serie temporal

- Mediana: **2 eventos/mes**; IQR: **3**.
- **2025-12** es el único mes completo por encima del p90 (6).
- **2026-11** tiene 8, pero es un mes parcial y no se compara.
- El resto de meses oscila entre 1 y 5; no hay tendencia consolidada.

## Cobertura y corroboración

- 63 eventos con segunda fuente; 2 solo documentados.
- 53 grupos de fuente para 65 eventos.
- La corroboración es periodística, no institucional. Una segunda fuente del mismo ecosistema no es una validación independiente fuerte.

## Qué se puede afirmar

- Hay **65 episodios documentados** en 24 meses.
- La frecuencia mensual es baja y dispersa.
- Hay concentración puntual en algunos aeropuertos, sin base para hablar de campaña.
- Los drones y las amenazas de bomba son las familias dominantes.
- La base no demuestra autoría, coordinación ni tendencia.

## Qué no se puede afirmar

- Que exista un aumento sostenido: 2026-11 es parcial.
- Que Moscú, Bruselas o Jersey sean “focos” comparables: no hay denominador de operaciones.
- Que la ausencia de país no sesgue solo por azar: hay un hueco de metadatos.
- Que una segunda fuente periodística equivalga a corroboración independiente.

## Acciones antes del informe

1. Separar **causa / respuesta / consecuencia**.
2. Unificar `bomb` y `bomb_threat`.
3. Completar país y región desde el aeropuerto, con fuente de metadatos.
4. Excluir 2026-11 de cualquier comparación mensual.
5. Cruzar los 4 registros revisados posteriores a v1.7 y decidir si entran en v1.8.
6. No calcular tasas por aeropuerto sin denominador de operaciones.

## Decisión

La base es suficiente para un **informe descriptivo de episodios**, no para un ranking de riesgo. El informe debe ser explícito sobre los 60 países vacíos, la mezcla de tipos y la falta de denominador.
