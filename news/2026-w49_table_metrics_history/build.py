"""Build the "Databricks esta semana" week 49 single image (1080x1350) as HTML.

Usage:
    python3 build.py <theme> <output.html>
    theme: "pino" | "bosque" | "medianoche" (see CLAUDE.md section 3)

Render to PNG with Chrome headless:
    google-chrome --headless=new --no-sandbox --hide-scrollbars --force-device-scale-factor=1 \
      --window-size=1080,1350 --screenshot=out.png file:///abs/path/out.html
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
LEVEL = "Intermedio"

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
    """Shared header and footer. Single image: no progress bar, counter or swipe cue."""
    byline = f'<span><b>{AUTHOR}</b> <span class="role">&middot; {ROLE}</span></span>'
    return (
        f'<div class="top"><span><span class="series">{SERIES} &middot; </span>'
        f'<span class="day">{WEEK}</span></span>'
        f'<span class="lvl">{LEVEL}</span></div><div class="rule"></div>'
        f'<div class="foot">{byline}<span></span></div>'
    )


def slide(tone: str, body: str) -> str:
    return f'<section class="slide {tone}">{chrome()}<div class="body">{body}</div></section>'


def defs(pairs: list[tuple[str, str]]) -> str:
    """Inline glossary rows: plain-language definition of each technical term."""
    rows = "".join(f'<div class="def"><dt>{t}</dt><dd>{d}</dd></div>' for t, d in pairs)
    return f'<dl class="defs">{rows}</dl>'


def mini_table(header: list[str], rows: list[list[str]], hot: tuple[int, int]) -> str:
    """Small result table drawn with divs; `hot` marks the critical cell (row, col)."""
    widths = ["flex:1.7", "flex:1.1", "flex:.9;text-align:right", "flex:1;text-align:right"]
    cell = "padding:9px 12px;font-family:Roboto Mono;font-size:25px"
    head = "".join(
        f'<span style="{widths[j]};{cell};font-family:Montserrat;font-weight:800;font-size:21px;'
        f'letter-spacing:.08em;color:var(--mut)">{h.upper()}</span>'
        for j, h in enumerate(header)
    )
    body = "".join(
        '<div style="display:flex;border-top:2px solid var(--rule)">'
        + "".join(
            f'<span style="{widths[j]};{cell};'
            f'{"color:var(--hl);font-weight:500" if (i, j) == hot else ""}">{v}</span>'
            for j, v in enumerate(r)
        )
        + "</div>"
        for i, r in enumerate(rows)
    )
    return f'<div style="display:flex">{head}</div>{body}'


def image() -> str:
    code = (
        '<span class="k">SELECT</span> table_name, table_owner,\n'
        '  active_bytes / <span class="n">1e9</span> <span class="k">AS</span> gb_activos,\n'
        '  time_travel_bytes / <span class="n">1e9</span> <span class="k">AS</span> gb_historial\n'
        '<span class="k">FROM</span> system.storage.table_metrics_history\n'
        '<span class="c">-- Solo la foto del día más reciente</span>\n'
        '<span class="k">WHERE</span> snapshot_date = (<span class="k">SELECT</span> <span class="f">MAX</span>(snapshot_date)\n'
        '  <span class="k">FROM</span> system.storage.table_metrics_history)\n'
        '<span class="k">ORDER BY</span> active_bytes <span class="k">DESC LIMIT</span> <span class="n">5</span>;'
    )
    result = mini_table(
        ["table_name", "owner", "gb_activos", "gb_historial"],
        [
            ["pedidos_bronze", "ingesta", "812", "1,240"],
            ["clientes_silver", "ana", "305", "41"],
        ],
        hot=(0, 3),
    )
    body = (
        '<div style="margin-top:34px;display:flex;gap:18px;align-items:center">'
        '<span class="tag">Para Data Engineers y admins</span>'
        '<span style="font-family:Montserrat;font-weight:700;font-size:22px;letter-spacing:.12em;'
        'color:var(--a1l)">COSTOS &middot; GA</span></div>'
        '<h2 style="font-size:72px;margin-top:22px">Cuánto pesa cada tabla, '
        '<span class="hl">día a día</span>.</h2>'
        + '<style>.defs{margin-top:22px}.def{padding:12px 0}</style>' + defs([
            ("System table", "Tabla que Databricks llena sola. La lees con SQL."),
            ("Time travel", "Versiones viejas que Delta guarda. Se pagan."),
        ])
        + '<p style="font-size:28px;line-height:1.3;margin-top:20px;color:var(--mut)">'
        'Ejemplo real: tus 5 tablas más pesadas y su historial.</p>'
        f'<div class="code" style="margin-top:14px;font-size:26px;line-height:1.42;padding:18px 26px">{code}</div>'
        '<div style="margin-top:16px;display:flex;justify-content:space-between;align-items:baseline">'
        '<span style="font-family:Montserrat;font-weight:800;font-size:21px;letter-spacing:.12em;color:var(--mut)">RESULTADO</span>'
        '<span style="font-size:24px;color:var(--mut);font-style:italic">Ilustrativo</span></div>'
        f'<div style="margin-top:6px">{result}</div>'
        '<p style="font-size:27px;line-height:1.3;margin-top:12px">'
        '<b style="font-family:Roboto Mono;font-weight:500">pedidos_bronze</b> paga más por historial que por datos actuales.</p>'
    )
    return slide("dark", body)


def main() -> None:
    theme, out = sys.argv[1], Path(sys.argv[2])
    css = (REPO / "design" / "theme.css").read_text(encoding="utf-8")
    html = (
        f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        f"<title>Databricks esta semana - Semana 49</title>"
        f"<style>{font_css()}\n{css}</style></head><body data-theme=\"{theme}\">{image()}</body></html>"
    )
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
