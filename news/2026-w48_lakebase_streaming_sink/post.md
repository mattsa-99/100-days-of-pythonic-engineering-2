# Databricks esta semana · Semana 48: Lakebase streaming sink ya es GA

| Campo | Valor |
|---|---|
| Fecha de publicación | lunes 2026-11-23, 11:00 a.m. hora Colombia |
| Fuente oficial | https://learn.microsoft.com/azure/databricks/release-notes/product/2026/november#lakebase-streaming-sink-is-generally-available (17 nov 2026) · https://docs.databricks.com/aws/en/release-notes/product/2026/november |
| Estado en Databricks | GA · Azure y AWS (aparece en las release notes de ambas). GCP: no confirmado. Escribir a un PostgreSQL externo con una conexión de Unity Catalog sigue en Public Preview |
| Paleta | `bosque` (pipeline y flujo de datos: de una tabla Delta a la base de datos de una app). Primera semana de la serie: no hay paleta anterior que evitar |
| Formato | GIF animado, se sube como foto (`2026-w48_lakebase_streaming_sink.gif`, 64 frames a 62 ms, ~4 s, 0.18 MB). Respaldo estático: `2026-w48_lakebase_streaming_sink.png` |
| Estado | Pendiente (borrador en la rama `drafts/news-2026-w48`) |
| Link | — |

## Por qué esta noticia

Es la novedad GA de la semana que más le cambia el día a día a la audiencia principal (Data Engineering): llevar datos del lakehouse a una app ya no exige un job de copia ni un `foreach` a mano; el mismo `writeStream` de Structured Streaming escribe en Lakebase (Postgres administrado por Databricks) con upsert. Se puede probar ya (GA, serverless con `AvailableNow`) y se muestra muy bien como flujo animado: filas que viajan de Delta a la tabla de la app. **Rol:** Data Engineers (y quien construye apps sobre datos).

Fuente de la semana: el correo "Databricks Weekly: semana del 2026-11-23" (destacados). El documento enlazado no se pudo leer con el conector de Claude Docs (no estaba disponible en esta ejecución), así que la elección y la verificación se hicieron directo en las release notes oficiales de Azure Databricks y AWS y en la documentación de la función.

Candidatas descartadas:
- **Retención configurable de system tables (GA, 18 nov, Azure y AWS)**: de 30 a 3,650 días, los primeros 395 gratis. Útil para costos y auditoría, pero lo configura solo un account admin y el ejemplo sería una pantalla de configuración. Queda como "También esta semana".
- **Nivel gratuito de Genie en Azure Databricks (blog)**: es una promoción de precio con fecha límite, sin ejemplo técnico que mostrar; no la encontré en las release notes, así que no la verifiqué.
- **Statement timeouts a nivel de SQL warehouse (GA)**: buena para costos, pero de menor impacto y poco visual.

## Estructura visual

Imagen única animada (GIF), lámina oscura, paleta `bosque`:
- Cabecera `DATABRICKS ESTA SEMANA · SEMANA 48` + píldora `INTERMEDIO`. Sin barra de progreso, sin contador, sin "Desliza".
- Kicker `PARA DATA ENGINEERS · GA` y titular "Del lakehouse a tu app, en **streaming**." (resaltado en "streaming").
- **Ejemplo real animado** (centro de la pieza): tabla Delta `main.sales.order_events` (1041 enviado, 1042 pagado, 1043 entregado) → carril `STREAMING · upsert` con chips de cada `order_id` que viajan → tabla de Lakebase `app_db.public.orders`, donde 1041 y 1043 se **actualizan** y 1042 se **inserta** (resaltado al llegar). Debajo, la franja `APP` muestra el último pedido que leyó de Lakebase y pulsos de consultas. Marcado `Ilustrativo`.
- Definiciones: Lakebase y Upsert.
- Código narrado (10 líneas, 26 px) con la sintaxis de la documentación: `readStream.table` → `outputMode("update")` → `upsertkey` → `checkpointLocation` → `trigger(availableNow=True)` → `toTable`.
- Pie: `Mateo Soto · Data Engineer`.
- Sin la textura de ruido de `theme.css` (se desactiva en el GIF: el ruido hace parpadear y pesar los frames).

Render: `python3 build.py bosque <carpeta_frames> 64` genera un HTML por frame (progreso `t` de 0 a 1) y `static.html`; Chromium headless captura cada frame a 1080x1350 y Pillow arma el GIF con una paleta compartida de 64 colores, `loop=0`, `optimize=True` (último frame con pausa de 372 ms). `preview/` trae el frame inicial, uno a la mitad y el final.

## Hook alternativo

"Tu tabla Delta ya tiene el dato. Tu app todavía no. Esta semana Databricks cerró esa brecha con una línea: `.toTable()` a Postgres."

## Antes de publicar

- [ ] VERIFICAR: la noticia y su estado (GA en Azure y AWS; GCP no confirmado) contra las release notes, el mismo día de publicar.
- [ ] VERIFICAR: el ejemplo de la lámina en un workspace. La sintaxis (`outputMode("update")`, `upsertkey`, `checkpointLocation`, `toTable("<catalog>.<schema>.<table>")`) sale de la documentación oficial "Connect to Lakebase", pero no se probó. `app_db` es el catalog de Unity Catalog creado al registrar la base de datos de Lakebase (nombre de ejemplo).
- [ ] VERIFICAR: `trigger(availableNow=True)` en serverless. La documentación dice que serverless exige `Trigger.AvailableNow()`; en Python se escribe `availableNow=True` (API estándar de Structured Streaming).
- [ ] VERIFICAR: la fuente del stream es `order_events`, una tabla Delta de solo inserciones (un evento por cambio de estado). Si la tabla de origen recibe `UPDATE` o `MERGE`, un `readStream` normal falla y hace falta otra técnica (ej. Change Data Feed). Por eso el ejemplo no usa una tabla `orders` que se actualiza.
- [ ] VERIFICAR: requisitos: Databricks Runtime 18 LTS o superior; merge strategies y `mergeSchema` desde Runtime 19. Lakeflow pipelines no están soportados.
- [ ] Completa o borra la línea `[TU ANÉCDOTA: ...]`.
- [ ] El GIF se sube con "Añadir una foto", no como video.

## Post (copiar y pegar)

```text
¿Tu app muestra el estado de un pedido con horas de atraso porque el dato vive en una tabla Delta?

El Lakebase streaming sink ya es GA en Databricks: de Delta a Postgres con un solo stream, sin jobs de copia 👇

Las tablas Delta son ideales para analítica, pero una app necesita leer fila por fila en milisegundos. Para eso está Lakebase (la base de datos Postgres administrada por Databricks).

Antes había que armar la copia a mano. Ahora el mismo writeStream de Structured Streaming (la API de Spark que procesa solo las filas nuevas) escribe directo en una tabla de Lakebase.

Lo que trae el GA:

1. Upsert → si la key (ej. order_id) ya existe, actualiza la fila; si no, la inserta.
2. AvailableNow en serverless → el stream procesa lo pendiente y se detiene.
3. Merge strategies → desde Databricks Runtime 19 decides columna por columna qué valor gana (ej. el del evento más reciente).
4. mergeSchema → si llega una columna nueva, se agrega sola a la tabla de Postgres (Runtime 19 o superior).

En la imagen te dejo el ejemplo: eventos de pedidos que pasan de una tabla Delta a la tabla que lee la app, con el código completo.

⚠️ GA en Azure y AWS. Escribir a un PostgreSQL externo con una conexión de Unity Catalog sigue en Public Preview.

[TU ANÉCDOTA: ¿cómo llevabas datos del lakehouse a una app antes de esto? Si no aplica, borra esta línea.]

¿Hoy cómo llegan tus datos del lakehouse a una app: job de copia, API o reverse ETL? ¿Qué es lo que más se te ha roto?

Si le sirve a alguien de tu equipo, compártelo ♻️

También esta semana: la retención de las system tables ya se configura hasta 10 años (GA).

Databricks esta semana · Semana 48. Sígueme para la serie 100 Days of Pythonic Engineering.

#Databricks #DataEngineering #100DaysOfPythonicEngineering
```

## Primer comentario

Fuente oficial: https://learn.microsoft.com/azure/databricks/structured-streaming/lakebase (Azure) · https://docs.databricks.com/aws/en/structured-streaming/lakebase (AWS) · Release notes: https://learn.microsoft.com/azure/databricks/release-notes/product/2026/november | Repo: github.com/mattsa-99/100-days-of-pythonic-engineering-2
