# Databricks esta semana · Semana 49: system table de tamaño de tablas (table_metrics_history) en GA

| Campo | Valor |
|---|---|
| Fecha de publicación | lunes 2026-12-07, 11:00 a.m. hora Colombia (el 8 de dic es festivo, el 7 no) |
| Fuente oficial | https://learn.microsoft.com/en-us/azure/databricks/release-notes/product/2026/november#table-metrics-history-system-table-is-now-generally-available (25 nov 2026) |
| Documentación | https://learn.microsoft.com/en-us/azure/databricks/admin/system-tables/table-metrics-history |
| Estado en Databricks | GA · Azure, AWS y GCP (las tres release notes de noviembre lo anuncian el 25 nov 2026; no disponible en regiones Azure China) |
| Paleta | `pino` |
| Formato | Imagen única (PNG) |
| Estado | Pendiente (borrador de PRUEBA, ejecución del viernes 4 dic 2026) |
| Link | — |

## Por qué esta noticia

La system table `system.storage.table_metrics_history` pasó a GA el 25 nov 2026 en las tres nubes: el tamaño diario de cada tabla managed de Unity Catalog (activo, time travel, lo que VACUUM puede liberar y el número de archivos), con 13 meses de historia, consultable con SQL. A casi cualquier equipo que paga storage le sirve (data engineers, admins de la plataforma, FinOps), se puede probar ya y el ejemplo cabe en una consulta. **Rol:** data engineers y admins (costos).

**Paleta `pino`:** es una noticia de ahorro de costo (encontrar espacio que se puede liberar). Es la primera noticia de la serie, así que no hay paleta anterior que evitar.
**Formato imagen única:** la novedad es una tabla que se consulta con un SELECT corto; no hay flujo que animar ni varios pasos. Primer formato de la serie.

**Fuente:** el correo "Databricks Weekly: semana del 2026-11-30" (reenviado el 4 dic). El documento semanal no se pudo leer en esta ejecución (el conector de Claude Docs no estaba en la sesión), así que se usaron los destacados del correo y se revisaron directamente las release notes oficiales de Azure, AWS y GCP del 23 al 30 nov.

**Descartadas:**
- `ai_decide` en GA (24 nov, función SQL de IA para analistas): fuerte, pero más de nicho que el storage; queda en "También esta semana".
- IPs de salida de serverless compute en GA (23 nov): útil, pero solo para quien administra firewalls y redes.
- Genie Migrate T-SQL a Lakeflow pipelines: el correo lo marca GA, pero las release notes oficiales lo dicen **Beta** (13 nov); la parte GA (conversión SQL) es de octubre.
- Impact analysis en el lineage de Unity Catalog (23 nov): Beta.

## Estructura visual

Imagen única oscura (`pino`), 1080 x 1350:
- Cabecera `DATABRICKS ESTA SEMANA · SEMANA 49` + píldora `BÁSICO`.
- Kicker `PARA DATA ENGINEERS Y ADMINS · GA` y titular "El tamaño de cada tabla, en un SELECT." (resaltado: SELECT).
- Definiciones: system table y VACUUM.
- **Ejemplo real** (más de un tercio de la lámina): frase que dice qué hace, consulta de la documentación oficial (tablas con más `vacuumable_bytes` en el snapshot más reciente) con comentario en español, y el resultado con 3 tablas de ejemplo (`sales.orders` resaltada). Marcado "Resultado ilustrativo, en GB".
- Pie: `Mateo Soto · Data Engineer`, sin barra, sin contador y sin "Desliza".

## Antes de publicar

- [ ] VERIFICAR: la noticia y su estado (GA en Azure, AWS y GCP) contra la fuente oficial, el mismo día de publicar.
- [ ] VERIFICAR: la consulta de la imagen. Sale de la documentación oficial ("Which tables have the most reclaimable storage?", sin el filtro de predictive optimization); idealmente córrela en tu workspace.
- [ ] VERIFICAR: el resultado es ilustrativo y está en GB; la columna real `vacuumable_bytes` devuelve bytes (bigint).
- [ ] VERIFICAR: "Databricks no cobra esos jobs de fondo" (la documentación dice que cubre el costo del serverless que calcula las métricas).
- [ ] Completa o borra la línea `[TU ANÉCDOTA: ...]`.
- [ ] Copy de 1,816 caracteres (dentro del rango 700 a 2,000).

## Post (copiar y pegar)

```text
¿Cuánto espacio ocupa cada tabla de tu lakehouse? En Databricks ya se responde con un SELECT.

Desde el 25 de noviembre está en GA la system table de métricas de almacenamiento. Te cuento qué trae y cómo usarla 👇

Una system table es una tabla de solo lectura que Databricks llena con datos de tu propia cuenta.

La nueva se llama system.storage.table_metrics_history. Cada día guarda una fila por cada tabla managed de Unity Catalog (las tablas cuyos archivos administra Databricks) y conserva 13 meses de historia.

Las columnas que más vas a usar:

1. active_bytes → lo que pesa la versión actual de la tabla.
2. time_travel_bytes → versiones viejas que guardas para time travel (consultar la tabla como estaba antes).
3. vacuumable_bytes → archivos viejos que VACUUM (el comando que borra lo que la tabla ya no usa) puede liberar.
4. active_files → cuántos archivos tiene. Muchos archivos para pocos bytes: candidata a OPTIMIZE (compactar archivos pequeños).

Tres preguntas que ahora respondes sin scripts:

1. Tablas más grandes → ordenas por active_bytes y ves el dueño en table_owner.
2. Costo por equipo → sumas active_bytes por catálogo.
3. Espacio por liberar → ordenas por vacuumable_bytes. En la imagen te dejo esa consulta.

⚠️ GA en Azure, AWS y GCP. Necesita serverless compute habilitado (Databricks no cobra esos jobs de fondo) y no incluye tablas de Hive metastore ni foreign tables.

[TU ANÉCDOTA: ¿cómo medías antes el tamaño de tus tablas? Si no aplica, borra esta línea.]

¿Cuál es la tabla más pesada que te has encontrado y qué la hacía crecer?

Si le sirve a alguien de tu equipo, compártelo ♻️

También esta semana: ai_decide pasó a GA.

Databricks esta semana · Semana 49. Sígueme para la serie 100 Days of Pythonic Engineering.

#Databricks #DataEngineering #100DaysOfPythonicEngineering
```

## Primer comentario

Fuente oficial: https://learn.microsoft.com/en-us/azure/databricks/release-notes/product/2026/november#table-metrics-history-system-table-is-now-generally-available | Documentación y consultas de ejemplo: https://learn.microsoft.com/en-us/azure/databricks/admin/system-tables/table-metrics-history | Repo: github.com/mattsa-99/100-days-of-pythonic-engineering-2
