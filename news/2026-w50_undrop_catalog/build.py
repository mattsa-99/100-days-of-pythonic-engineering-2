"""Build the "Databricks esta semana" week 50 image (1 slide, 1080x1350) as HTML.

Usage:
    python3 build.py <theme> <output.html>
    theme: "pino" | "bosque" | "medianoche" (see CLAUDE.md section 3)
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parents[1]
FONTS = REPO / "design" / "fonts"
AUTHOR = "Mateo Soto"
ROLE = "Data Engineer"
SERIES = "Databricks esta semana"
WEEK = "Semana 50"
LEVEL = "Básico"

FONT_FILES: list[tuple[str, int, str]] = [
    ("Montserrat", 700, "montserrat-latin-700-normal.woff2"),
    ("Montserrat", 800, "montserrat-latin-800-normal.woff2"),
    ("Montserrat", 900, "montserrat-latin-900-normal.woff2"),
    ("Roboto", 400, "roboto-latin-400-normal.woff2"),
    ("Roboto", 500, "roboto-latin-500-normal.woff2"),
    ("Roboto", 700, "roboto-latin-700-normal.woff2"),
    ("Roboto Mono", 400, "roboto-mono-latin-400-normal.woff2"),
    ("Roboto Mono", 500, "roboto-mono-latin-500-normal.woff2"),
]


def font_css() -> str:
    """Return @font-face rules with the font files embedded as base64."""
    rules = []
    for family, weight, rel in FONT_FILES:
        data = base64.b64encode((FONTS / rel).read_bytes()).decode()
        rules.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "\n".join(rules)


def chrome() -> str:
    """Header and footer for a single image: no progress bar, counter or swipe cue."""
    byline = f'<span><b>{AUTHOR}</b> <span class="role">&middot; {ROLE}</span></span>'
    return (
        f'<div class="top"><span><span class="series">{SERIES} &middot; </span>'
        f'<span class="day">{WEEK}</span></span><span class="lvl">{LEVEL}</span></div>'
        f'<div class="rule"></div><div class="foot">{byline}<span></span></div>'
    )


def slide(tone: str, body: str) -> str:
    return f'<section class="slide {tone}">{chrome()}<div class="body">{body}</div></section>'


def defs(pairs: list[tuple[str, str]]) -> str:
    """Inline glossary rows: plain-language definition of each technical term."""
    rows = "".join(f'<div class="def"><dt>{t}</dt><dd>{d}</dd></div>' for t, d in pairs)
    return f'<dl class="defs">{rows}</dl>'


def image() -> str:
    code = (
        '<span class="c">-- 1. Vuelve el catálogo (llega vacío)</span>\n'
        '<span class="k">UNDROP CATALOG</span> sales;\n'
        '<span class="c">-- 2. Busca los schemas y recupéralos</span>\n'
        '<span class="k">SHOW SCHEMAS DROPPED IN</span> sales;\n'
        '<span class="k">UNDROP SCHEMA</span> sales.retail;\n'
        '<span class="c">-- 3. Igual con las tablas</span>\n'
        '<span class="k">SHOW TABLES DROPPED IN</span> sales.retail;\n'
        '<span class="k">UNDROP TABLE</span> sales.retail.invoices;'
    )
    body = (
        '<div style="margin-top:36px"><div class="kicker">Unity Catalog &middot; Para todos los roles</div>'
        '<h2 style="font-size:72px">&iquest;Borraste un catálogo? Ya hay <span class="hl">UNDROP</span>.</h2></div>'
        + defs([
            ("Catálogo", "Guarda schemas; cada schema guarda tablas."),
            ("Unity Catalog", "Donde Databricks gestiona permisos y nombres."),
        ])
        + '<p style="font-size:30px;line-height:1.35;margin-top:30px">'
        '<b>Ejemplo real:</b> alguien corrió <span style="font-family:Roboto Mono;color:var(--hl)">DROP CATALOG sales CASCADE</span>. '
        '</p><p style="font-size:30px;line-height:1.35">Se recupera de arriba hacia abajo:</p>'
        f'<div class="code" style="margin-top:20px;font-size:28px;line-height:1.5;padding:24px 32px">{code}</div>'
        '<p class="cap" style="font-size:28px;color:var(--mut);margin-top:22px">'
        '<b style="color:#E7F3F1">Ojo:</b> tienes 7 días por defecto y cada UNDROP trae un solo nivel. '
        'GA en Azure, AWS y GCP.</p>'
    )
    return slide("dark", body)


def main() -> None:
    theme, out = sys.argv[1], Path(sys.argv[2])
    css = (REPO / "design" / "theme.css").read_text(encoding="utf-8")
    html = (
        f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        f"<title>Databricks esta semana - Semana 50 - UNDROP</title>"
        f"<style>{font_css()}\n{css}</style></head><body data-theme=\"{theme}\">{image()}</body></html>"
    )
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
