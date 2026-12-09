# Databricks esta semana · Semana 50: UNDROP CATALOG y UNDROP SCHEMA (GA)

| Campo | Valor |
|---|---|
| Fecha de publicación | lunes 2026-12-07, 11:00 a.m. hora Colombia (borrador de PRUEBA generado el miércoles 2026-12-09) |
| Fuente oficial | https://learn.microsoft.com/azure/databricks/release-notes/product/2026/december#undrop-catalog-and-undrop-schema-are-generally-available (3 dic 2026) · https://docs.databricks.com/aws/en/release-notes/product/2026/december · https://docs.databricks.com/gcp/en/release-notes/product/2026/december |
| Estado en Databricks | GA · Azure, AWS y GCP (entrada del 3 dic 2026 en las release notes de las tres nubes). Databricks SQL y Databricks Runtime 19 o superior. Solo Unity Catalog |
| Paleta | `bosque`: gobierno de datos (Unity Catalog) y algo para guardar. La semana anterior (w49) fue `pino` |
| Formato | GIF animado, se sube como foto (`2026-w50_undrop_catalog.gif`, 60 frames a 80 ms = 4.8 s, 0.20 MB). Respaldo estático: `2026-w50_undrop_catalog.png` |
| Nivel | Básico |
| Estado | Pendiente (borrador en la rama `drafts/news-2026-w50-prueba-1209b`) |
| Link | — |

## Por qué esta noticia

Es la novedad de la semana que le cambia el día a día a más gente: cualquiera que trabaje sobre Unity Catalog (analistas, data engineers, data scientists, admins) puede borrar un catálogo o un schema por error, y hasta ahora UNDROP solo existía para tablas y volúmenes. Es GA en las tres nubes, se prueba hoy y se muestra con un ejemplo SQL de 3 comandos. **Rol:** todos los roles (gobierno, con impacto directo en ingeniería y análisis).

**Por qué GIF y no imagen única:** la clave de la noticia es el orden (catálogo → schema → tabla, un nivel por comando, y lo que no recuperas sigue borrado). Eso se entiende mejor viendo cómo vuelve cada nivel mientras se ilumina su línea de SQL. Formatos previos: w48 GIF, w49 PNG, así que no se repite un formato tres lunes seguidos.

Descartadas:
- **REPLACE USING flows (GA, 1 dic, Runtime 18.2+)**: muy útil, pero solo para data engineers con Lakeflow pipelines o streaming tables. Va como "También esta semana" y a la Reserva.
- **External knowledge sources en Genie (GA, 3 dic)**: conecta Power BI como fuente de contexto para Genie; público más acotado (BI con Power BI). Reserva.
- **Rewind en Spark Declarative Pipelines**: solo aparece en el blog como Beta y sin nube confirmada.
- **Genie Agents como subagents (2 dic)**: Beta.

Fuente usada: el correo "Databricks Weekly: semana del 7 de diciembre de 2026" (el más reciente). El documento enlazado no se pudo leer (no hay conector de Claude Docs en la sesión), así que se tomaron los destacados del correo y se verificó todo en las release notes oficiales de diciembre (Azure, AWS y GCP) y en las páginas de UNDROP CATALOG y UNDROP SCHEMA. Nota: las release notes ya traen entradas del 7 y 8 dic (ej. ABAC en views GA); pertenecen a la semana 50 y quedan para el próximo lunes.

## Estructura visual

GIF animado, una lámina oscura (`bosque`), 1080x1350:
- Cabecera `DATABRICKS ESTA SEMANA · SEMANA 50` + píldora `BÁSICO`. Sin barra de progreso, contador ni "Desliza".
- Kicker `UNITY CATALOG · GA · PARA TODOS LOS ROLES` y titular "¿Borraste un catálogo? Ya hay **UNDROP**."
- Definiciones: Unity Catalog y Catálogo.
- Ejemplo real (centro de la pieza, más de la mitad de la lámina): alguien corrió `DROP CATALOG sales CASCADE`. Bloque SQL narrado con 3 pasos (`UNDROP CATALOG sales` → `UNDROP SCHEMA sales.retail` → `UNDROP TABLE sales.retail.invoices`); la línea del paso activo se ilumina.
- Árbol animado `sales` → `retail` / `finance` → `invoices` / `customers` / `budget`: todo empieza punteado ("borrado"); cada paso rellena su caja y un punto viaja por el conector. Al final `finance`, `customers` y `budget` siguen borrados.
- Advertencia: cada UNDROP trae un solo nivel; lo que no recuperes sigue borrado; 7 días por defecto.

## Hook alternativo

"Alguien corrió DROP CATALOG en producción. Desde esta semana, tiene arreglo en Databricks."

## Antes de publicar

- [ ] VERIFICAR: la noticia y su estado (GA en Azure, AWS y GCP) contra la fuente oficial el día de publicar.
- [ ] VERIFICAR: el ejemplo del GIF en un workspace (Databricks SQL o Runtime 19+). `UNDROP CATALOG`, `UNDROP SCHEMA` y `UNDROP TABLE` salen de los ejemplos oficiales de las páginas de UNDROP CATALOG y UNDROP SCHEMA; falta probar `UNDROP TABLE` sobre una tabla borrada por el `CASCADE` del catálogo.
- [ ] VERIFICAR: "7 días por defecto" (según la doc; si el catálogo tiene un periodo de recuperación personalizado, aplica ese). Para catálogos con managed storage location se necesita además `CREATE MANAGED STORAGE` (no va en la pieza).
- [ ] Completa o borra la línea `[TU ANÉCDOTA: ...]`.
- [ ] El GIF se sube como **foto** (botón "Añadir una foto"), no como video.
- [ ] Ejecución de PRUEBA (miércoles 9 dic, segunda corrida): ya existen `drafts/news-2026-w50` (imagen única, borrador real) y `drafts/news-2026-w50-prueba-1209` (este mismo GIF). Esta rama solo re-renderiza el GIF y verifica de nuevo la fuente (9 dic). Elige uno antes de pasar a main.

## Post (copiar y pegar)

```text
¿Alguien borró un catálogo entero en Databricks? Desde esta semana se recupera con SQL.

UNDROP CATALOG y UNDROP SCHEMA ya son GA. Te explico cómo funcionan y el orden para no dejar nada atrás 👇

Primero, el contexto. En Unity Catalog (la capa de Databricks que gestiona nombres y permisos) todo vive en 3 niveles: catálogo → schema → tabla.

Hasta ahora, UNDROP solo existía para tablas y volúmenes. Si alguien corría DROP CATALOG ... CASCADE, lo demás se perdía con él.

Lo que necesitas saber antes de usarlo:

1. UNDROP CATALOG → recupera el catálogo con su dueño, permisos y tags, pero llega vacío.
2. UNDROP SCHEMA → recupera cada schema, uno por uno. SHOW SCHEMAS DROPPED te dice cuáles hay.
3. UNDROP TABLE → recupera cada tabla, después de su schema.
4. Plazo → 7 días por defecto, o el periodo de recuperación que tenga configurado el catálogo.

La clave es el orden: de arriba hacia abajo, un nivel por comando. Lo que no recuperes sigue borrado. En la animación lo ves paso a paso.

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
