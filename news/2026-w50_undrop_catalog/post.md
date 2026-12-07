# Databricks esta semana · Semana 50: UNDROP CATALOG y UNDROP SCHEMA (GA)

| Campo | Valor |
|---|---|
| Fecha de publicación | lunes 2026-12-07, 11:00 a.m. hora Colombia |
| Fuente oficial | https://learn.microsoft.com/azure/databricks/release-notes/product/2026/december#undrop-catalog-and-undrop-schema-are-generally-available (3 dic 2026) · también en docs.databricks.com (AWS y GCP) |
| Estado en Databricks | GA · Azure, AWS y GCP (release notes de las tres nubes, 3 dic 2026). Databricks SQL y Databricks Runtime 19 o superior. Solo Unity Catalog |
| Paleta | `bosque` (gobierno de datos, Unity Catalog, algo para guardar). Primera semana de la serie: no hay paleta anterior que evitar |
| Formato | Imagen única (PNG): es una sintaxis corta en 3 pasos, cabe en una lámina con el ejemplo ocupando más de un tercio |
| Estado | Pendiente |
| Link | — |

## Por qué esta noticia

Es la novedad de la semana que le sirve a más gente: cualquiera que trabaje con Unity Catalog (analistas, data engineers, data scientists y admins) puede borrar un catálogo o un schema por error, y hasta ahora solo había UNDROP para tablas y volúmenes. Es GA en las tres nubes, se prueba hoy mismo y se muestra con un ejemplo SQL de 8 líneas. **Rol:** todos los roles (gobierno, con impacto directo en ingeniería y análisis).

Descartadas:
- **REPLACE USING flows (GA, 1 dic)**: muy útil, pero solo para data engineers con Lakeflow pipelines o streaming tables. Reserva.
- **External knowledge sources en Genie (GA, 3 dic)**: conecta Power BI como fuente de contexto para Genie; el público es más acotado (BI con Power BI). Reserva.
- **Rewind en Spark Declarative Pipelines**: solo aparece en el blog como Beta y sin nube confirmada.
- **Genie Agents como subagents**: Beta.

Fuente usada: el correo "Databricks Weekly: semana del 7 de diciembre de 2026". El documento enlazado no se pudo leer (no había conector de Claude Docs en la sesión), así que se tomaron los destacados del correo y se verificó todo en las release notes oficiales de diciembre (Azure, AWS y GCP).

## Estructura visual

Imagen única, oscura (`bosque`):
- Cabecera `DATABRICKS ESTA SEMANA · SEMANA 50` + píldora `BÁSICO`.
- Kicker `UNITY CATALOG · PARA TODOS LOS ROLES` y titular "¿Borraste un catálogo? Ya hay **UNDROP**."
- Definiciones: Catálogo y Unity Catalog.
- Ejemplo real (centro de la pieza): `DROP CATALOG sales CASCADE` por error y la recuperación en 3 pasos, de arriba hacia abajo: `UNDROP CATALOG` → `SHOW SCHEMAS DROPPED` + `UNDROP SCHEMA` → `SHOW TABLES DROPPED` + `UNDROP TABLE`.
- Advertencia: 7 días por defecto, cada UNDROP trae un solo nivel, GA en Azure, AWS y GCP.

## Hook alternativo

"Alguien corrió DROP CATALOG en producción. Desde esta semana, tiene arreglo en Databricks."

## Antes de publicar

- [ ] VERIFICAR: la noticia y su estado (GA en Azure, AWS y GCP) contra la fuente oficial el día de publicar.
- [ ] VERIFICAR: el ejemplo de la imagen en un workspace (Databricks SQL o Runtime 19+). Sintaxis tomada de las páginas oficiales de UNDROP CATALOG y UNDROP SCHEMA; `SHOW TABLES DROPPED IN` y `UNDROP TABLE` aparecen en el ejemplo oficial de UNDROP SCHEMA. Falta probar `UNDROP TABLE` sobre una tabla borrada por el `CASCADE` del catálogo.
- [ ] VERIFICAR: "7 días por defecto" (según la doc oficial; si hay un periodo de recuperación personalizado en el catálogo, aplica ese).
- [ ] Completa o borra la línea `[TU ANÉCDOTA: ...]`.
- [ ] Hoy es lunes 7 de diciembre (no es festivo; el festivo es el martes 8): se publica hoy a las 11:00 a.m. hora Colombia.

## Post (copiar y pegar)

```text
¿Alguien borró un catálogo entero en Databricks? Desde esta semana se puede recuperar con una línea de SQL.

UNDROP CATALOG y UNDROP SCHEMA ya son GA. Te explico cómo funcionan y el orden correcto para no perder nada 👇

Primero, el contexto. En Unity Catalog (la capa de Databricks que gestiona permisos y nombres) todo vive en 3 niveles: catálogo → schema → tabla.

Hasta ahora, UNDROP solo existía para tablas y volúmenes. Si alguien corría DROP CATALOG ... CASCADE, el resto se perdía con él.

Lo que hay que saber antes de usarlo:

1. UNDROP CATALOG → recupera el catálogo con su dueño, permisos y tags, pero llega vacío.
2. UNDROP SCHEMA → recupera cada schema. Los encuentras con SHOW SCHEMAS DROPPED.
3. UNDROP TABLE → recupera las tablas, una por una, después del schema.
4. Tiempo límite → 7 días por defecto, o el periodo de recuperación que configures.

La clave es el orden: de arriba hacia abajo. En la imagen te dejo el ejemplo completo.

⚠️ GA en Azure, AWS y GCP, en Databricks SQL y Databricks Runtime 19 o superior. Solo para objetos de Unity Catalog.

[TU ANÉCDOTA: ¿alguna vez viste un DROP por error en un ambiente compartido? Si no aplica, borra esta línea.]

¿Cuál ha sido el DROP más caro que has visto en un proyecto de datos?

Si le sirve a alguien de tu equipo, compártelo ♻️

También esta semana: los REPLACE USING flows de Lakeflow ya son GA.

Databricks esta semana · Semana 50. Sígueme para la serie 100 Days of Pythonic Engineering.

#Databricks #UnityCatalog #100DaysOfPythonicEngineering
```

## Primer comentario

Fuente oficial (release notes, 3 dic 2026): https://learn.microsoft.com/azure/databricks/release-notes/product/2026/december#undrop-catalog-and-undrop-schema-are-generally-available
Documentación de UNDROP CATALOG: https://learn.microsoft.com/azure/databricks/sql/language-manual/sql-ref-syntax-ddl-undrop-catalog
Repo: github.com/mattsa-99/100-days-of-pythonic-engineering-2
