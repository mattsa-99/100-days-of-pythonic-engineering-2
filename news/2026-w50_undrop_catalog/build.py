"""Build the "Databricks esta semana" week 50 animated GIF frames (1080x1350) as HTML.

Each frame is a standalone HTML file drawn from a progress value t in [0, 1]
(no CSS animations), following CLAUDE.md section 4, "Formatos alternativos".

Usage:
    python3 build.py <theme> <output_dir> [frames]
    theme: "pino" | "bosque" | "medianoche" (see CLAUDE.md section 3)

Writes <output_dir>/frame-000.html ... and <output_dir>/static.html (last frame).
Chrome headless captures each frame and Pillow assembles the GIF with one
shared palette, loop=0 and optimize=True.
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
FRAMES = 60
BOX_H = 58
# tighter glossary rows so the example fits on one image
EXTRA_CSS = ".tight .defs{margin-top:20px}.tight .def{padding:12px 0}"

# Timeline: each UNDROP step owns a window of t; the last 30% holds the result.
STEPS: list[tuple[float, float]] = [(0.10, 0.28), (0.30, 0.48), (0.50, 0.68)]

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
    """Header and footer for a GIF: no progress bar, counter or swipe cue."""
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


def progress(t: float, step: int) -> float:
    """Return how far (0 to 1) the given UNDROP step has advanced at time t."""
    start, end = STEPS[step]
    if t <= start:
        return 0.0
    if t >= end:
        return 1.0
    return (t - start) / (end - start)


def active_step(t: float) -> int:
    """Return the index of the step running at time t, or -1 if none is running."""
    for i, (start, end) in enumerate(STEPS):
        if start <= t < end + 0.02:
            return i
    return -1


def code_block(t: float) -> str:
    """SQL example: each step's two lines light up while that step runs."""
    lines = [
        ("-- 1. Vuelve el catálogo (llega vacío)", '<span class="k">UNDROP CATALOG</span> sales;'),
        ("-- 2. Luego cada schema, uno por uno", '<span class="k">UNDROP SCHEMA</span> sales.retail;'),
        ("-- 3. Luego cada tabla, una por una", '<span class="k">UNDROP TABLE</span> sales.retail.invoices;'),
    ]
    now = active_step(t)
    out = []
    for i, (comment, sql) in enumerate(lines):
        on = i == now
        bg = "color-mix(in srgb, var(--a1) 28%, #05141A)" if on else "transparent"
        bar = "var(--a1l)" if on else "transparent"
        out.append(
            f'<div style="background:{bg};border-left:6px solid {bar};padding:2px 0 2px 26px">'
            f'<div class="c">{comment}</div><div>{sql}</div></div>'
        )
    return (
        '<div class="code" style="margin-top:18px;font-size:27px;line-height:1.42;'
        'padding:14px 30px 14px 4px;white-space:pre">' + "".join(out) + "</div>"
    )


def node(name: str, p: float, x: int, y: int, w: int) -> str:
    """One Unity Catalog object box: dashed while dropped, solid once recovered."""
    border = "var(--a1l)" if p > 0 else "rgba(231,243,241,.32)"
    style = "solid" if p > 0 else "dashed"
    fill = f"{p * 100:.1f}%"
    label_color = "#E7F3F1" if p > 0 else "var(--mut)"
    status = "recuperado" if p >= 1.0 else ("..." if p > 0 else "borrado")
    status_color = "var(--a1l)" if p > 0 else "var(--mut)"
    return (
        f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{BOX_H}px;'
        f'border:2px {style} {border};border-radius:4px;overflow:hidden">'
        f'<div style="position:absolute;left:0;top:0;bottom:0;width:{fill};'
        f'background:color-mix(in srgb, var(--a1) 30%, var(--inkbg))"></div>'
        f'<div style="position:relative;height:100%;padding:0 12px;display:flex;align-items:center;'
        f'justify-content:space-between">'
        f'<span style="font-family:Roboto Mono;font-weight:500;font-size:26px;color:{label_color}">{name}</span>'
        f'<span style="font-family:Roboto;font-size:24px;color:{status_color}">{status}</span></div></div>'
    )


def link(x1: int, y1: int, x2: int, y2: int, p: float) -> str:
    """Elbow connector between two boxes, with a dot travelling while it restores."""
    mid = (x1 + x2) // 2
    color = "var(--a1l)" if p > 0 else "rgba(231,243,241,.22)"
    dash = "" if p > 0 else ' stroke-dasharray="6 6"'
    path = f"M{x1},{y1} H{mid} V{y2} H{x2}"
    dot = ""
    if 0 < p < 1:
        # position along the three segments, proportional to their lengths
        segs = [(x1, y1, mid, y1), (mid, y1, mid, y2), (mid, y2, x2, y2)]
        lengths = [abs(a - c) + abs(b - d) for a, b, c, d in segs]
        dist = p * sum(lengths)
        for (a, b, c, d), length in zip(segs, lengths):
            if dist <= length or length == 0:
                f = dist / length if length else 0
                cx, cy = a + (c - a) * f, b + (d - b) * f
                break
            dist -= length
        dot = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="var(--hl)"/>'
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2"{dash}/>{dot}'


def tree(t: float) -> str:
    """Catalog -> schemas -> tables, recovered level by level as t advances."""
    p1, p2, p3 = (progress(t, i) for i in range(3))
    col_x, w, h = [0, 312, 624], 288, BOX_H
    heads = "".join(
        f'<div style="position:absolute;left:{x}px;top:0;font-family:Montserrat;font-weight:800;'
        f'font-size:22px;letter-spacing:.12em;color:var(--mut)">{head}</div>'
        for x, head in zip(col_x, ["1 &middot; CATÁLOGO", "2 &middot; SCHEMA", "3 &middot; TABLA"])
    )
    # top of each box (relative to the boxes area); centre = top + h / 2
    inv_y, cust_y, budget_y = 0, 70, 140
    retail_y, finance_y = 35, 140
    sales_y = (retail_y + finance_y) // 2
    c = h // 2
    top = 40
    svg = (
        f'<svg width="912" height="{top + 200}" style="position:absolute;left:0;top:0">'
        f'<g transform="translate(0,{top})">'
        + link(col_x[0] + w, sales_y + c, col_x[1], retail_y + c, p2)
        + link(col_x[0] + w, sales_y + c, col_x[1], finance_y + c, 0)
        + link(col_x[1] + w, retail_y + c, col_x[2], inv_y + c, p3)
        + link(col_x[1] + w, retail_y + c, col_x[2], cust_y + c, 0)
        + link(col_x[1] + w, finance_y + c, col_x[2], budget_y + c, 0)
        + "</g></svg>"
    )
    boxes = (
        node("sales", p1, col_x[0], sales_y, w)
        + node("retail", p2, col_x[1], retail_y, w)
        + node("finance", 0, col_x[1], finance_y, w)
        + node("invoices", p3, col_x[2], inv_y, w)
        + node("customers", 0, col_x[2], cust_y, w)
        + node("budget", 0, col_x[2], budget_y, w)
    )
    return (
        f'<div style="position:relative;height:{top + 200}px;margin-top:20px">{svg}{heads}'
        f'<div style="position:absolute;left:0;top:{top}px;right:0;bottom:0">{boxes}</div></div>'
    )


def frame(t: float) -> str:
    """Draw the whole image at progress t."""
    body = (
        '<div style="margin-top:30px"><div class="kicker" style="margin-bottom:16px">Unity Catalog &middot; GA &middot; Para todos los roles</div>'
        '<h2 style="font-size:66px">&iquest;Borraste un catálogo? Ya hay <span class="hl">UNDROP</span>.</h2></div>'
        + '<div class="tight">' + defs([
            ("Unity Catalog", "Donde Databricks gestiona nombres y permisos."),
            ("Catálogo", "Guarda schemas; cada schema guarda tablas."),
        ]) + "</div>"
        + '<p style="font-size:29px;line-height:1.35;margin-top:22px"><b>Ejemplo real:</b> alguien corrió '
        '<span style="font-family:Roboto Mono;color:var(--a1l)">DROP CATALOG sales CASCADE</span>.</p>'
        + code_block(t)
        + tree(t)
        + '<p class="cap" style="font-size:27px;color:var(--mut);margin-top:16px;line-height:1.35">'
        '<b style="color:#E7F3F1">Ojo:</b> cada UNDROP trae un solo nivel. Lo que no recuperes '
        'sigue borrado. Plazo: 7 días por defecto.</p>'
    )
    return slide("dark", body)


def page(theme: str, css: str, fonts: str, t: float) -> str:
    return (
        f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        f"<title>Databricks esta semana - Semana 50 - UNDROP</title>"
        f"<style>{fonts}\n{css}\n{EXTRA_CSS}</style></head><body data-theme=\"{theme}\">{frame(t)}</body></html>"
    )


def main() -> None:
    theme, out = sys.argv[1], Path(sys.argv[2])
    total = int(sys.argv[3]) if len(sys.argv) > 3 else FRAMES
    out.mkdir(parents=True, exist_ok=True)
    css = (REPO / "design" / "theme.css").read_text(encoding="utf-8")
    fonts = font_css()
    for i in range(total):
        t = i / (total - 1)
        (out / f"frame-{i:03d}.html").write_text(page(theme, css, fonts, t), encoding="utf-8")
    (out / "static.html").write_text(page(theme, css, fonts, 1.0), encoding="utf-8")
    print("wrote", total, "frames to", out)


if __name__ == "__main__":
    main()
