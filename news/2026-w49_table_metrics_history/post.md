# Databricks esta semana · Semana 49: system table de historial de tamaño de tablas (`system.storage.table_metrics_history`)

| Campo | Valor |
|---|---|
| Fecha de publicación | lunes 2026-11-30, 11:00 a.m. hora Colombia |
| Fuente oficial | https://docs.databricks.com/aws/en/release-notes/product/2026/november#table-metrics-history-system-table-is-now-generally-available (25 nov 2026) · Doc: https://docs.databricks.com/aws/en/admin/system-tables/table-metrics-history |
| Estado en Databricks | GA (release note del 25 nov en AWS; la doc de GCP no lleva etiqueta de preview) · Azure: la doc todavía dice Public Preview (despliegue escalonado) |
| Paleta | `pino`: es una noticia de costo de almacenamiento (ver y recortar lo que pagas). Es la primera semana de la serie, no hay paleta previa que evitar |
| Formato | Imagen única (PNG): el ejemplo es una consulta SQL corta y su resultado, cabe en una lámina. Primera semana, no hay formatos previos |
| Nivel | Intermedio |
| Estado | Pendiente (borrador) |
| Link | — |

## Por qué esta noticia

Le sirve a cualquiera que paga storage en Databricks: con una consulta SQL ves cuánto pesa cada tabla administrada de Unity Catalog, día a día, con dueño, y cuánto de ese peso es historial (time travel) o basura que `VACUUM` puede borrar. Se puede usar ya (GA, sin costo por los jobs que la llenan) y se muestra muy bien con un ejemplo real. **Rol:** Data Engineers y admins de plataforma (costos / FinOps).

Fuente usada: el correo del digest no se pudo leer (Gmail pidió volver a iniciar sesión), así que la noticia salió directamente de las release notes oficiales del 23 al 29 de noviembre (Azure Databricks y docs.databricks.com).

Candidatas descartadas:
- **Genie Migrate convierte T-SQL (SQL Server, Synapse) en Lakeflow pipelines (GA en Azure, 24 nov):** muy relevante para equipos en Azure, pero en AWS figura como Beta, exige activar "Migration Projects Experimental Features" y no puedo mostrar una salida real de la conversión sin inventarla.
- **Impact analysis en el lineage de Unity Catalog (23 nov):** gran visual para gobierno, pero está en Beta.
- **Artifact Registry GA (23 nov):** imágenes de contenedor como activos de Unity Catalog; le sirve a un grupo más pequeño (ML / plataforma).
- **IPs de salida de serverless compute GA (23 nov):** útil para redes y seguridad, poco visual y de nicho.

## Estructura visual

Imagen única (oscura, `pino`), 1080x1350:
- Cabecera `DATABRICKS ESTA SEMANA · SEMANA 49` + píldora `INTERMEDIO`.
- Etiqueta `PARA DATA ENGINEERS Y ADMINS` + `COSTOS · GA`.
- Titular: "Cuánto pesa cada tabla, **día a día**."
- Definiciones: system table y time travel.
- Ejemplo real (más de un tercio de la lámina): frase previa + consulta SQL de 8 líneas sobre `system.storage.table_metrics_history` (las 5 tablas más pesadas de la foto más reciente, con dueño, GB activos y GB de historial) + mini tabla de resultado (Ilustrativo) con el dato crítico resaltado: `pedidos_bronze` guarda 1,240 GB de historial frente a 812 GB activos.
- Pie: `Mateo Soto · Data Engineer`. Sin barra de progreso, contador ni "Desliza".

## Hook alternativo

> Tu tabla bronze ocupa 800 GB... y pagas 1.2 TB más por versiones viejas que nadie consulta.

## Antes de publicar

- [ ] VERIFICAR: el estado GA el mismo día de publicar. En AWS lo dice la release note del 25 nov; en Azure la doc (19 nov) todavía dice Public Preview. Si en Azure sigue en Preview, la etiqueta `COSTOS · GA` de la imagen es correcta para AWS/GCP, pero el copy ya aclara lo de Azure.
- [ ] VERIFICAR: la consulta de la imagen en un workspace. Sale de los ejemplos oficiales ("What are my largest tables by active size?" y "Which tables retain the most time-travel data?"), combinados; lo único añadido es dividir por `1e9` para mostrar GB (literal DOUBLE de Databricks SQL).
- [ ] VERIFICAR: que la tabla tenga datos en tu workspace (necesita serverless compute activo; sin él, las columnas de tamaño salen `NULL`).
- [ ] Los números de la mini tabla son ilustrativos (marcado en la lámina).
- [ ] Completa o borra la línea `[TU ANÉCDOTA: ...]`.
- [ ] Publicar a las 11:00 a.m. hora Colombia y anotar día y hora en la tabla de Métricas de `news/README.md`.

## Post (copiar y pegar)

```text
¿Sabes cuánto pesa cada tabla de tu lakehouse y cuánto pagas por versiones viejas que nadie consulta?

Desde esta semana, Databricks te lo dice con una consulta SQL. Te explico qué es y te dejo el ejemplo en la imagen 👇

La novedad es system.storage.table_metrics_history, una system table (tabla que Databricks llena sola con datos de tu cuenta y que lees con SQL).

Cada día guarda una fila por cada tabla administrada de Unity Catalog, aunque no haya cambiado. El historial dura 13 meses.

Lo que te muestra por tabla:

1. active_bytes → el tamaño de la versión actual.
2. time_travel_bytes → las versiones viejas que Delta guarda para consultar o restaurar (time travel). También se pagan.
3. vacuumable_bytes → datos vencidos que VACUUM (el comando que borra archivos viejos) puede liberar.
4. table_owner → a quién preguntarle antes de borrar algo.

Con eso puedes encontrar tus tablas más pesadas, repartir el costo de storage por catálogo y ver qué tablas guardan más historial que datos.

⚠️ Es GA según la release note de AWS del 25 de noviembre. En Azure la documentación todavía dice Public Preview. Necesita serverless compute activo, pero Databricks no te cobra los jobs que la llenan.

[TU ANÉCDOTA: ¿alguna vez encontraste una tabla que pesaba mucho más de lo que creías? Si no aplica, borra esta línea.]

¿Cuál es la tabla más pesada de tu workspace y cuánto de ese peso es historial?

Si le sirve a alguien de tu equipo, compártelo ♻️

También esta semana: Genie Migrate ya convierte T-SQL de SQL Server y Synapse en Lakeflow pipelines (GA en Azure).

Databricks esta semana · Semana 49. Sígueme para la serie 100 Days of Pythonic Engineering.

#Databricks #FinOps #100DaysOfPythonicEngineering
```

## Primer comentario

Fuente oficial: https://docs.databricks.com/aws/en/release-notes/product/2026/november#table-metrics-history-system-table-is-now-generally-available | Documentación y consultas de ejemplo: https://docs.databricks.com/aws/en/admin/system-tables/table-metrics-history | Repo: github.com/mattsa-99/100-days-of-pythonic-engineering-2
