"""Build the week 48 news piece (animated GIF, 1080x1350): Lakebase streaming sink GA.

Each frame is a standalone HTML page drawn for a progress value ``t`` in [0, 1]
(no CSS animations), so Chrome headless can capture it and Pillow can join the
frames into a GIF (CLAUDE.md section 4, "Formatos alternativos").

Usage:
    python3 build.py <theme> <out_dir> [frames]
    theme: "pino" | "bosque" | "medianoche" (see CLAUDE.md section 3)
    Writes <out_dir>/frame_000.html ... and <out_dir>/static.html (final state).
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
WEEK = "Semana 48"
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

# Events in the Delta table and the rows they produce in Lakebase.
EVENTS: list[tuple[str, str]] = [("1041", "enviado"), ("1042", "pagado"), ("1043", "entregado")]
BEFORE: dict[str, str] = {"1041": "pagado", "1043": "enviado"}
LAUNCH = [0.04, 0.24, 0.44]  # when each event leaves the Delta table
TRAVEL = 0.24  # share of the loop an event spends on the way
FLASH = 0.16  # how long an updated row stays highlighted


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
        f'<span class="day">{WEEK}</span></span>'
        f'<span class="lvl">{LEVEL}</span></div><div class="rule"></div>'
        f'<div class="foot">{byline}<span></span></div>'
    )


def slide(tone: str, body: str) -> str:
    return f'<section class="slide {tone}">{chrome()}<div class="body">{body}</div></section>'


def ease(x: float) -> float:
    """Smooth in-out curve for positions, clamped to [0, 1]."""
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def arrival(k: int) -> float:
    return LAUNCH[k] + TRAVEL


def table_box(title: str, sub: str, rows: list[tuple[str, str, str]]) -> str:
    """Small table drawn with divs. Each row: (order_id, status, state)."""
    cell = "padding:4px 12px;font-family:Roboto Mono;font-size:25px"
    head = (
        '<div style="display:flex;font-family:Montserrat;font-weight:800;font-size:20px;'
        'letter-spacing:.1em;color:var(--mut)">'
        f'<span style="{cell};font-family:Montserrat;font-size:20px;width:46%">ORDER_ID</span>'
        f'<span style="{cell};font-family:Montserrat;font-size:20px">STATUS</span></div>'
    )
    body = ""
    for oid, status, state in rows:
        if state == "hot":
            style = "background:var(--hl);color:var(--inkbg)"
        elif state == "ghost":
            style = "color:transparent"
        else:
            style = ""
        body += (
            f'<div style="display:flex;border-top:2px solid var(--rule);{style}">'
            f'<span style="{cell};width:46%">{oid}</span>'
            f'<span style="{cell};font-weight:500">{status}</span></div>'
        )
    return (
        '<div style="border:2px solid var(--a1);border-radius:4px;padding:12px 8px 8px">'
        '<div style="font-family:Montserrat;font-weight:800;font-size:22px;letter-spacing:.12em;'
        f'color:var(--a1l);padding:0 12px">{title}</div>'
        f'<div style="font-family:Roboto Mono;font-size:24px;color:var(--mut);padding:0 12px 6px">{sub}</div>'
        f"{head}{body}</div>"
    )


def flow(t: float) -> str:
    """Animated diagram: Delta rows travel to Lakebase and the app reads them."""
    # Source table: an event is highlighted while it leaves.
    src_rows = []
    for k, (oid, status) in enumerate(EVENTS):
        leaving = LAUNCH[k] - 0.04 <= t < LAUNCH[k] + 0.08
        src_rows.append((oid, status, "hot" if leaving else ""))
    delta = table_box("TABLA DELTA", "main.sales.order_events", src_rows)

    # Target table: rows change only when their event arrives (upsert).
    dst_rows = []
    last_update = None
    for k, (oid, status) in enumerate(EVENTS):
        arrived = t >= arrival(k)
        if arrived:
            last_update = (oid, status, k)
        hot = arrived and t < arrival(k) + FLASH
        if oid in BEFORE:
            shown = status if arrived else BEFORE[oid]
            dst_rows.append((oid, shown, "hot" if hot else ""))
        else:
            dst_rows.append((oid, status, "hot" if hot else ("" if arrived else "ghost")))
    lakebase = table_box("LAKEBASE", "app_db.public.orders", dst_rows)

    # Chips on the lane between both tables.
    lane_w = 166
    chips = ""
    for k, (oid, status) in enumerate(EVENTS):
        p = (t - LAUNCH[k]) / TRAVEL
        if 0 <= p <= 1:
            x = ease(p) * (lane_w - 92)
            chips += (
                f'<div style="position:absolute;left:{x:.1f}px;top:{100 + k * 38}px;width:92px;height:32px;'
                'background:var(--a1l);color:var(--inkbg);border-radius:3px;font-family:Roboto Mono;'
                f'font-size:24px;font-weight:500;display:flex;align-items:center;justify-content:center">{oid}</div>'
            )
    track = "".join(
        f'<div style="position:absolute;left:0;right:0;top:{116 + k * 38}px;height:2px;'
        'background:var(--rule)"></div>'
        for k in range(3)
    )
    lane = (
        f'<div style="position:relative;width:{lane_w}px;flex:none">'
        '<div style="position:absolute;top:14px;left:0;right:0;text-align:center;font-family:Montserrat;'
        'font-weight:800;font-size:20px;letter-spacing:.12em;color:var(--a1l);line-height:1.25">'
        'STREAMING<br><span style="font-family:Roboto Mono;font-weight:400;font-size:22px;'
        'letter-spacing:0;color:var(--mut)">upsert</span></div>'
        '<div style="position:absolute;bottom:4px;left:0;right:0;text-align:center;font-size:24px;'
        'font-style:italic;color:var(--mut)">Ilustrativo</div>'
        f"{track}{chips}</div>"
    )

    # App strip: queries pulse toward Lakebase and show the latest row.
    pulses = ""
    for j in range(4):
        p = (t * 2 + j / 4) % 1
        pulses += (
            f'<div style="position:absolute;top:13px;left:{p * 200:.1f}px;width:12px;height:12px;'
            'background:var(--a1l);border-radius:1px"></div>'
        )
    if last_update is None:
        app_text = 'Pedido 1041: <b style="color:#E7F3F1">pagado</b>'
    else:
        oid, status, k = last_update
        fresh = t < arrival(k) + FLASH
        color = "var(--hl)" if fresh else "#E7F3F1"
        app_text = f'Pedido {oid}: <b style="color:{color}">{status}</b>'
    app = (
        '<div style="display:flex;align-items:center;gap:22px;margin-top:10px;border-top:2px solid var(--rule);'
        'padding-top:8px">'
        '<span class="tag">App</span>'
        f'<span style="font-family:Roboto Mono;font-size:26px;color:var(--mut);flex:1;white-space:nowrap">{app_text}</span>'
        '<span style="font-size:24px;color:var(--mut)">lee de Lakebase</span>'
        '<div style="position:relative;width:212px;height:38px;flex:none">'
        '<div style="position:absolute;top:18px;left:0;right:0;height:2px;background:var(--rule)"></div>'
        f"{pulses}</div></div>"
    )

    return (
        '<div style="display:flex;align-items:stretch;margin-top:22px">'
        f'<div style="flex:1">{delta}</div>{lane}<div style="flex:1">{lakebase}</div></div>'
        f"{app}"
    )


def defs(pairs: list[tuple[str, str]]) -> str:
    """Compact glossary rows: plain-language definition of each technical term."""
    rows = "".join(
        '<div style="display:flex;gap:24px;align-items:baseline;padding:7px 0;'
        'border-top:2px solid var(--rule)">'
        f'<span style="flex:none;width:170px;font-family:Montserrat;font-weight:800;font-size:22px;'
        f'letter-spacing:.12em;text-transform:uppercase;color:var(--a1l)">{t}</span>'
        f'<span style="font-size:26px;line-height:1.3">{d}</span></div>'
        for t, d in pairs
    )
    return f'<div style="margin-top:12px;border-bottom:2px solid var(--rule)">{rows}</div>'


def code() -> str:
    """The real example: stream a Delta table into a Lakebase table (official syntax)."""
    return (
        '<div class="code" style="font-size:26px;line-height:1.36;padding:14px 28px;margin-top:8px">'
                '(spark.readStream.<span class="f">table</span>(<span class="s">"main.sales.order_events"</span>)\n'
        '  .writeStream.<span class="f">outputMode</span>(<span class="s">"update"</span>)\n'
        '  <span class="c"># 1. Upsert: si el pedido existe, lo actualiza</span>\n'
        '  .<span class="f">option</span>(<span class="s">"upsertkey"</span>, <span class="s">"order_id"</span>)\n'
        '  <span class="c"># 2. Checkpoint: d&oacute;nde anota lo ya escrito</span>\n'
        '  .<span class="f">option</span>(<span class="s">"checkpointLocation"</span>,\n'
        '          <span class="s">"/Volumes/main/sales/chk/orders"</span>)\n'
        '  <span class="c"># 3. Serverless: procesa lo nuevo y para</span>\n'
        '  .<span class="f">trigger</span>(availableNow=<span class="k">True</span>)\n'
        '  .<span class="f">toTable</span>(<span class="s">"app_db.public.orders"</span>))</div>'
    )


def frame(t: float) -> str:
    """One complete slide for progress t."""
    body = (
        '<div style="margin-top:12px"><div class="kicker">Para Data Engineers &middot; GA</div>'
        '<h2 style="font-size:54px">Del lakehouse a tu app, en <span class="hl">streaming</span>.</h2></div>'
        + flow(t)
        + defs([
            ("Lakebase", "Postgres administrado por Databricks, para apps."),
            ("Upsert", "Si la key existe, actualiza la fila; si no, inserta."),
        ])
        + '<p style="font-size:26px;line-height:1.3;color:var(--mut);margin-top:10px">'
        'En c&oacute;digo: lee solo los eventos <b style="color:#E7F3F1">nuevos</b> y los escribe en Lakebase.</p>'
        + code()
    )
    return slide("dark", body)


def page(theme: str, t: float) -> str:
    css = (REPO / "design" / "theme.css").read_text(encoding="utf-8")
    return (
        '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
        "<title>Semana 48 - Lakebase streaming sink</title>"
        f"<style>{font_css()}\n{css}\n.slide::after{{display:none}}</style></head>"
        f'<body data-theme="{theme}">{frame(t)}</body></html>'
    )


def main() -> None:
    theme, out = sys.argv[1], Path(sys.argv[2])
    frames = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    out.mkdir(parents=True, exist_ok=True)
    for i in range(frames):
        (out / f"frame_{i:03d}.html").write_text(page(theme, i / (frames - 1)), encoding="utf-8")
    (out / "static.html").write_text(page(theme, 1.0), encoding="utf-8")
    print("wrote", frames, "frames to", out)


if __name__ == "__main__":
    main()
