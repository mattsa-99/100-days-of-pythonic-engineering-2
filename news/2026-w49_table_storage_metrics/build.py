"""Build the Databricks news single image for ISO week 2026-W49 (1080x1350) as HTML.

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
WEEK = "Semana 49"
LEVEL = "B&aacute;sico"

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
    """Header and footer for a single image: no progress bar, no counter, no swipe cue."""
    byline = f'<span><b>{AUTHOR}</b> <span class="role">&middot; {ROLE}</span></span>'
    return (
        f'<div class="top"><span><span class="series">{SERIES} &middot; </span>'
        f'<span class="day">{WEEK}</span></span>'
        f'<span class="lvl">{LEVEL}</span></div><div class="rule"></div>'
        f'<div class="foot">{byline}</div>'
    )


def slide(tone: str, body: str) -> str:
    return f'<section class="slide {tone}">{chrome()}<div class="body">{body}</div></section>'


def defs(pairs: list[tuple[str, str]]) -> str:
    """Inline glossary rows: plain-language definition of each technical term."""
    rows = "".join(f'<div class="def"><dt>{t}</dt><dd>{d}</dd></div>' for t, d in pairs)
    return f'<dl class="defs" style="margin-top:20px">{rows}</dl>'


def result_table(header: list[str], rows: list[list[str]], hot_row: int) -> str:
    """Query result drawn with divs; the critical value uses the highlight color."""
    cell = "padding:6px 14px;font-family:Roboto Mono;font-size:26px"
    widths = ["flex:1.4", "flex:1"]
    head = "".join(
        f'<span style="{widths[j]};{cell};font-family:Montserrat;font-weight:800;font-size:22px;'
        f'letter-spacing:.1em;color:var(--mut);{"text-align:right" if j else ""}">{h.upper()}</span>'
        for j, h in enumerate(header)
    )
    body = ""
    for i, r in enumerate(rows):
        tds = ""
        for j, v in enumerate(r):
            color = "color:var(--hl);font-weight:500" if (i == hot_row and j == 1) else ""
            align = "text-align:right" if j else ""
            tds += f'<span style="{widths[j]};{cell};{color};{align}">{v}</span>'
        body += f'<div style="display:flex;border-top:2px solid var(--rule)">{tds}</div>'
    return f'<div style="display:flex">{head}</div>{body}'


def s1() -> str:
    code = (
        '<span class="c">-- Espacio por liberar, en la foto m&aacute;s nueva</span>\n'
        '<span class="k">SELECT</span> table_name, vacuumable_bytes\n'
        '<span class="k">FROM</span> system.storage.table_metrics_history\n'
        '<span class="k">WHERE</span> snapshot_date = (\n'
        '  <span class="k">SELECT</span> <span class="f">MAX</span>(snapshot_date)\n'
        '  <span class="k">FROM</span> system.storage.table_metrics_history)\n'
        '<span class="k">ORDER BY</span> vacuumable_bytes <span class="k">DESC</span>\n'
        '<span class="k">LIMIT</span> <span class="n">3</span>;'
    )
    table = result_table(
        ["table_name", "vacuumable_bytes"],
        [["sales.orders", "310 GB"], ["web.clicks", "95 GB"], ["crm.customers", "12 GB"]],
        hot_row=0,
    )
    body = (
        '<div style="margin-top:26px"><div class="kicker" style="margin-bottom:14px">'
        'Para data engineers y admins &middot; GA</div>'
        '<h2 style="font-size:64px">El tama&ntilde;o de cada tabla, en un '
        '<span class="hl">SELECT</span>.</h2></div>'
        + defs([
            ("System table", "Tabla de solo lectura que Databricks llena con datos de tu cuenta."),
            ("VACUUM", "Borra los archivos viejos que la tabla ya no usa."),
        ])
        + '<div style="display:flex;justify-content:space-between;align-items:baseline;margin:24px 0 8px">'
        '<div class="kicker" style="margin:0">Ejemplo real</div>'
        '<span style="font-size:24px;color:var(--mut);font-style:italic">Resultado ilustrativo, en GB</span></div>'
        '<p style="font-size:27px;line-height:1.35;color:var(--mut);margin-bottom:12px">'
        'Las 3 tablas con m&aacute;s espacio que VACUUM puede liberar hoy:</p>'
        f'<div class="code" style="font-size:26px;padding:18px 28px;line-height:1.42">{code}</div>'
        f'<div style="margin-top:16px">{table}</div>'
    )
    return slide("dark", body)


def main() -> None:
    theme, out = sys.argv[1], Path(sys.argv[2])
    css = (REPO / "design" / "theme.css").read_text(encoding="utf-8")
    html = (
        f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        f"<title>Databricks esta semana - Semana 49</title>"
        f"<style>{font_css()}\n{css}</style></head><body data-theme=\"{theme}\">{s1()}</body></html>"
    )
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
