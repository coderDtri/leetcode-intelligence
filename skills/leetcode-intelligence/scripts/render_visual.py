#!/usr/bin/env python3
"""Zero-dependency DSA diagram (SVG) and interactive animated walkthrough (HTML) generator."""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SUPPORTED_TYPES = ("array_pointers", "sliding_window", "stack_queue", "dp_table", "tree_graph")
WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}
XML_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def slugify(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip().lower()).strip("-")
    if not cleaned:
        return "dsa-visual"
    if cleaned in WINDOWS_RESERVED:
        return f"vis-{cleaned}"
    return cleaned


def esc(val: Any) -> str:
    cleaned = XML_CTRL_RE.sub("", str(val))
    return html.escape(cleaned, quote=True)


def _is_real_number(val: Any) -> bool:
    if isinstance(val, bool):
        return False
    if isinstance(val, int):
        return True
    return isinstance(val, float) and math.isfinite(val)


def _is_plain_int(val: Any) -> bool:
    return not isinstance(val, bool) and isinstance(val, int)


def _reject_nonfinite(constant: str) -> Any:
    raise ValueError(f"Non-standard JSON numeric constant not allowed: {constant!r}")


def validate_spec(spec: Any) -> dict[str, Any]:
    if not isinstance(spec, dict):
        raise ValueError("Visual spec root must be a JSON object")
    kind = spec.get("type", "array_pointers")
    if not isinstance(kind, str) or kind not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported visual type {kind!r}; expected one of {SUPPORTED_TYPES}")
    steps = spec.get("steps")
    if not isinstance(steps, list) or not steps or len(steps) > 200:
        raise ValueError("Visual spec must contain a non-empty 'steps' list (max 200)")
    notepad = spec.get("notepad_steps", [])
    if not isinstance(notepad, list) or len(notepad) > 50:
        raise ValueError("'notepad_steps' must be a list of strings (max 50)")

    for i, st in enumerate(steps):
        if not isinstance(st, dict):
            raise ValueError(f"steps[{i}] must be a JSON object")
        state = st.get("state")
        if state is not None and (not isinstance(state, dict) or len(state) > 50):
            raise ValueError(f"steps[{i}].state must be a JSON object (max 50 keys) or null")
        if kind in {"array_pointers", "sliding_window"}:
            vals = st.get("values")
            if not isinstance(vals, list) or len(vals) > 100:
                raise ValueError(f"steps[{i}].values must be a list (max 100)")
            if st.get("pointers") is not None and not isinstance(st.get("pointers"), dict):
                raise ValueError(f"steps[{i}].pointers must be an object")
        elif kind == "stack_queue":
            items = st.get("items")
            if not isinstance(items, list) or len(items) > 100:
                raise ValueError(f"steps[{i}].items must be a list (max 100)")
        elif kind == "dp_table":
            grid = st.get("grid")
            if not isinstance(grid, list) or not grid or len(grid) > 50 or not all(isinstance(r, list) and len(r) <= 50 for r in grid):
                raise ValueError(f"steps[{i}].grid must be a non-empty list of rows (max 50x50)")
            for lbl_key in ("row_labels", "col_labels"):
                if st.get(lbl_key) is not None and not isinstance(st[lbl_key], list):
                    raise ValueError(f"steps[{i}].{lbl_key} must be a list")
            if st.get("active") is not None:
                act = st["active"]
                if not isinstance(act, (list, tuple)) or len(act) != 2 or not all(_is_plain_int(x) for x in act):
                    raise ValueError(f"steps[{i}].active must be a 2-int [r, c] pair")
            if st.get("deps") is not None and not isinstance(st["deps"], list):
                raise ValueError(f"steps[{i}].deps must be a list")
        elif kind == "tree_graph":
            nodes = st.get("nodes")
            edges = st.get("edges", [])
            if not isinstance(nodes, list) or len(nodes) > 100 or not all(isinstance(n, dict) for n in nodes):
                raise ValueError(f"steps[{i}].nodes must be a list of node objects (max 100)")
            for n in nodes:
                for coord in ("x", "y"):
                    if coord in n and n[coord] is not None and (not _is_plain_int(n[coord]) or not 0 <= int(n[coord]) <= 4000):
                        raise ValueError(f"steps[{i}] node {coord} must be an int in 0..4000")
            if not isinstance(edges, list) or len(edges) > 300:
                raise ValueError(f"steps[{i}].edges must be a list (max 300)")
    return spec


def demo_spec(kind: str) -> dict[str, Any]:
    if kind == "sliding_window":
        return {
            "title": "Sliding Window Demo (Max Sum Subarray Size 3)",
            "type": "sliding_window",
            "notepad_steps": [
                "Track window [l..r] and running sum.",
                "Expand r right until window reaches size 3.",
                "Slide l forward by subtracting nums[l] to maintain valid size.",
            ],
            "steps": [
                {"values": [2, 1, 5, 1, 3, 2], "l": 0, "r": 0, "note": "Start at l=0, r=0; sum=2", "state": {"sum": 2, "best": 2}},
                {"values": [2, 1, 5, 1, 3, 2], "l": 0, "r": 2, "note": "Window size 3 reached: sum=8", "state": {"sum": 8, "best": 8}},
                {"values": [2, 1, 5, 1, 3, 2], "l": 1, "r": 3, "note": "Slide [1..3]: drop 2, add 1 -> sum=7", "state": {"sum": 7, "best": 8}},
                {"values": [2, 1, 5, 1, 3, 2], "l": 2, "r": 4, "note": "Slide [2..4]: drop 1, add 3 -> sum=9!", "state": {"sum": 9, "best": 9}},
            ],
        }
    if kind == "stack_queue":
        return {
            "title": "Monotonic Stack Demo (Next Greater Element)",
            "type": "stack_queue",
            "notepad_steps": [
                "Maintain decreasing values on stack.",
                "Pop smaller elements while current value beats stack top.",
                "Push current candidate onto stack.",
            ],
            "steps": [
                {"items": [2], "label": "Stack", "note": "Push 2", "state": {"i": 0, "curr": 2}},
                {"items": [2, 1], "label": "Stack", "note": "1 < 2 -> push 1", "state": {"i": 1, "curr": 1}},
                {"items": [5], "label": "Stack", "note": "5 > 1 and 5 > 2 -> pop both, push 5", "state": {"i": 2, "curr": 5}},
            ],
        }
    if kind == "dp_table":
        return {
            "title": "2D DP State Table Demo (Grid Paths)",
            "type": "dp_table",
            "notepad_steps": [
                "Base cases: top row and left column each have 1 path.",
                "Transition: dp[r][c] = dp[r-1][c] + dp[r][c-1].",
                "Fill row by row from top-left to bottom-right.",
            ],
            "steps": [
                {
                    "row_labels": ["r0", "r1", "r2"],
                    "col_labels": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, "?", ""], [1, "", ""]],
                    "active": [1, 1],
                    "deps": [[0, 1], [1, 0]],
                    "note": "Cell (1,1) combines Top (0,1) + Left (1,0) = 2",
                    "state": {"dp[1][1]": 2},
                },
                {
                    "row_labels": ["r0", "r1", "r2"],
                    "col_labels": ["c0", "c1", "c2"],
                    "grid": [[1, 1, 1], [1, 2, 3], [1, 3, 6]],
                    "active": [2, 2],
                    "deps": [[1, 2], [2, 1]],
                    "note": "Target (2,2) = 3 + 3 = 6 paths",
                    "state": {"answer": 6},
                },
            ],
        }
    if kind == "tree_graph":
        return {
            "title": "BFS Graph Frontier Demo",
            "type": "tree_graph",
            "notepad_steps": [
                "Mark source visited BEFORE pushing to queue.",
                "Pop front node, inspect unvisited neighbors.",
                "Enqueue unvisited neighbors with dist + 1.",
            ],
            "steps": [
                {
                    "nodes": [
                        {"id": "0", "status": "active", "dist": 0},
                        {"id": "1", "status": "unvisited", "dist": "∞"},
                        {"id": "2", "status": "unvisited", "dist": "∞"},
                        {"id": "3", "status": "unvisited", "dist": "∞"},
                    ],
                    "edges": [["0", "1"], ["0", "2"], ["1", "3"], ["2", "3"]],
                    "note": "Start at node 0 (enqueue neighbors 1 and 2)",
                    "state": {"queue": "[1, 2]"},
                },
                {
                    "nodes": [
                        {"id": "0", "status": "visited", "dist": 0},
                        {"id": "1", "status": "active", "dist": 1},
                        {"id": "2", "status": "queued", "dist": 1},
                        {"id": "3", "status": "queued", "dist": 2},
                    ],
                    "edges": [["0", "1"], ["0", "2"], ["1", "3"], ["2", "3"]],
                    "note": "Visit 1 -> mark & enqueue 3 at enqueue time (avoids duplicate enqueue from 2!)",
                    "state": {"queue": "[2, 3]"},
                },
            ],
        }
    return {
        "title": "Two Pointers Demo (Container Geometry)",
        "type": "array_pointers",
        "notepad_steps": [
            "Start at widest bounds L=0, R=n-1.",
            "Area is capped by min(h[L], h[R]) * (R - L).",
            "Move the shorter wall inward to seek taller water level.",
        ],
        "steps": [
            {
                "values": [1, 8, 6, 2, 5, 4, 8, 3, 7],
                "pointers": {"L": 0, "R": 8},
                "bars": True,
                "note": "L=0(h=1), R=8(h=7) -> area=8*1=8; move shorter wall L",
                "state": {"area": 8, "best": 8},
            },
            {
                "values": [1, 8, 6, 2, 5, 4, 8, 3, 7],
                "pointers": {"L": 1, "R": 8},
                "bars": True,
                "note": "L=1(h=8), R=8(h=7) -> area=7*7=49; move shorter wall R",
                "state": {"area": 49, "best": 49},
            },
        ],
    }


def _svg_open(width: int, height: int, title: str, note: Any) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" style="background:#0f172a;border-radius:12px;font-family:Consolas,monospace;">',
        f'<text x="24" y="30" fill="#f8fafc" font-size="16" font-weight="bold">{esc(title)}</text>',
        f'<text x="24" y="52" fill="#94a3b8" font-size="12">{esc(note or "")}</text>',
    ]


def _svg_close(parts: list[str], state: dict[str, Any] | None, height: int) -> str:
    if state:
        state_str = " | ".join(f"{k}={v}" for k, v in state.items())
        parts.append(f'<text x="24" y="{height - 14}" fill="#fbbf24" font-size="12">{esc(state_str)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def _svg_array_or_window(step: dict[str, Any], kind: str, title: str) -> str:
    values = step["values"]
    n = max(1, len(values))
    cell_w, gap, pad_x = 58, 8, 36
    width = max(540, pad_x * 2 + n * (cell_w + gap))
    bars = bool(step.get("bars", False))
    height = 315 if bars else 210
    parts = _svg_open(width, height, title, step.get("note", ""))

    l_idx = step.get("l")
    r_idx = step.get("r")
    raw_ptrs = step.get("pointers") or {}
    pointers: dict[str, int] = {
        str(k): v for k, v in raw_ptrs.items() if _is_plain_int(v)
    }

    if (
        kind == "sliding_window"
        and _is_plain_int(l_idx)
        and _is_plain_int(r_idx)
        and 0 <= l_idx <= r_idx < n
    ):
        wx = pad_x + l_idx * (cell_w + gap) - 5
        ww = (r_idx - l_idx + 1) * (cell_w + gap) - gap + 10
        parts.append(
            f'<rect x="{wx}" y="72" width="{ww}" height="74" rx="10" fill="#1d4ed8" fill-opacity="0.22" stroke="#38bdf8" stroke-width="2" stroke-dasharray="5,3"/>'
        )
        pointers.setdefault("L", l_idx)
        pointers.setdefault("R", r_idx)

    numeric_vals = [abs(float(v)) for v in values if _is_real_number(v)]
    max_v = max(numeric_vals + [1.0])
    base_y = 225 if bars else 134

    for idx, val in enumerate(values):
        x = pad_x + idx * (cell_w + gap)
        in_win = _is_plain_int(l_idx) and _is_plain_int(r_idx) and l_idx <= idx <= r_idx
        is_active = idx in pointers.values() or in_win
        fill = "#1e3a8a" if is_active else "#1e293b"
        stroke = "#38bdf8" if is_active else "#475569"

        if bars and _is_real_number(val):
            bar_h = max(12, int((abs(float(val)) / max_v) * 120))
            by = base_y - bar_h
            bar_fill = "#7f1d1d" if float(val) < 0 else fill
            parts.append(f'<rect x="{x + 8}" y="{by}" width="{cell_w - 16}" height="{bar_h}" rx="4" fill="{bar_fill}" stroke="{stroke}" stroke-width="2"/>')
            parts.append(f'<text x="{x + cell_w // 2}" y="{by - 6}" text-anchor="middle" fill="#e2e8f0" font-size="12">{esc(val)}</text>')
        else:
            cell_y = base_y - 52
            parts.append(f'<rect x="{x}" y="{cell_y}" width="{cell_w}" height="52" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
            parts.append(f'<text x="{x + cell_w // 2}" y="{cell_y + 31}" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="bold">{esc(val)}</text>')

        parts.append(f'<text x="{x + cell_w // 2}" y="{base_y + 18}" text-anchor="middle" fill="#94a3b8" font-size="11">[{idx}]</text>')

    by_idx: dict[int, list[str]] = {}
    for pname, pidx in pointers.items():
        if 0 <= pidx < n:
            by_idx.setdefault(pidx, []).append(pname)
    for pidx, names in by_idx.items():
        x = pad_x + pidx * (cell_w + gap) + cell_w // 2
        parts.append(f'<text x="{x}" y="{base_y + 38}" text-anchor="middle" fill="#38bdf8" font-size="13" font-weight="bold">▲ {esc(",".join(names))}</text>')

    return _svg_close(parts, step.get("state"), height)


def _svg_stack_queue(step: dict[str, Any], title: str) -> str:
    items = step["items"]
    n = max(1, len(items))
    width = max(520, 80 + n * 76)
    height = 210
    parts = _svg_open(width, height, title, step.get("note", ""))
    parts.append(f'<text x="24" y="92" fill="#38bdf8" font-size="12">{esc(step.get("label", "Container"))} (bottom/front → top/back):</text>')
    for idx, val in enumerate(items):
        x = 24 + idx * 72
        is_top = idx == len(items) - 1
        fill = "#065f46" if is_top else "#1e293b"
        stroke = "#34d399" if is_top else "#475569"
        parts.append(f'<rect x="{x}" y="106" width="62" height="48" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        parts.append(f'<text x="{x + 31}" y="135" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="bold">{esc(val)}</text>')
    if not items:
        parts.append('<text x="24" y="132" fill="#64748b" font-size="13">[ empty ]</text>')
    return _svg_close(parts, step.get("state"), height)


def _svg_dp_table(step: dict[str, Any], title: str) -> str:
    grid = step["grid"]
    rows = len(grid)
    cols = max((len(r) for r in grid), default=1)
    row_labels = step.get("row_labels") or [f"r{i}" for i in range(rows)]
    col_labels = step.get("col_labels") or [f"c{j}" for j in range(cols)]
    active = tuple(step.get("active") or [-1, -1])
    deps = {
        tuple(d)
        for d in (step.get("deps") or [])
        if isinstance(d, (list, tuple)) and len(d) == 2 and all(_is_plain_int(x) for x in d)
    }

    cell_w, cell_h = 62, 42
    start_x, start_y = 84, 96
    width = max(520, start_x + cols * cell_w + 36)
    height = max(220, start_y + rows * cell_h + 56)
    parts = _svg_open(width, height, title, step.get("note", ""))

    for c in range(cols):
        cx = start_x + c * cell_w + cell_w // 2
        lbl = col_labels[c] if c < len(col_labels) else f"c{c}"
        parts.append(f'<text x="{cx}" y="{start_y - 10}" text-anchor="middle" fill="#94a3b8" font-size="12">{esc(lbl)}</text>')

    for r in range(rows):
        ry = start_y + r * cell_h
        rlbl = row_labels[r] if r < len(row_labels) else f"r{r}"
        parts.append(f'<text x="{start_x - 12}" y="{ry + 25}" text-anchor="end" fill="#94a3b8" font-size="12">{esc(rlbl)}</text>')
        for c in range(cols):
            val = grid[r][c] if c < len(grid[r]) else ""
            cx = start_x + c * cell_w
            if (r, c) == active:
                fill, stroke = "#1d4ed8", "#38bdf8"
            elif (r, c) in deps:
                fill, stroke = "#78350f", "#fbbf24"
            else:
                fill, stroke = "#1e293b", "#475569"
            parts.append(f'<rect x="{cx + 2}" y="{ry + 2}" width="{cell_w - 4}" height="{cell_h - 4}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
            parts.append(f'<text x="{cx + cell_w // 2}" y="{ry + 26}" text-anchor="middle" fill="#f8fafc" font-size="14" font-weight="bold">{esc(val)}</text>')

    return _svg_close(parts, step.get("state"), height)


def _svg_tree_graph(step: dict[str, Any], title: str) -> str:
    nodes = step["nodes"]
    edges = step.get("edges") or []
    n = max(1, len(nodes))
    coords: dict[str, tuple[int, int]] = {}
    base_cx, base_cy, radius = 280, 162, 82
    for idx, node in enumerate(nodes):
        nid = str(node.get("id", idx))
        if _is_plain_int(node.get("x")) and _is_plain_int(node.get("y")):
            coords[nid] = (int(node["x"]), int(node["y"]))
        else:
            angle = (2 * math.pi * idx) / n - math.pi / 2
            coords[nid] = (int(base_cx + radius * math.cos(angle) * 1.45), int(base_cy + radius * math.sin(angle)))

    max_x = max([p[0] for p in coords.values()] + [480]) + 80
    max_y = max([p[1] for p in coords.values()] + [255]) + 75
    width = max(560, max_x)
    height = max(330, max_y)
    parts = _svg_open(width, height, title, step.get("note", ""))

    for edge in edges:
        if isinstance(edge, (list, tuple)) and len(edge) >= 2 and str(edge[0]) in coords and str(edge[1]) in coords:
            x1, y1 = coords[str(edge[0])]
            x2, y2 = coords[str(edge[1])]
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2"/>')

    status_colors = {
        "active": ("#1d4ed8", "#38bdf8"),
        "queued": ("#78350f", "#fbbf24"),
        "visiting": ("#78350f", "#fbbf24"),
        "visited": ("#065f46", "#34d399"),
        "unvisited": ("#1e293b", "#64748b"),
    }
    for idx, node in enumerate(nodes):
        nid = str(node.get("id", idx))
        x, y = coords[nid]
        fill, stroke = status_colors.get(str(node.get("status", "unvisited")), ("#1e293b", "#64748b"))
        parts.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        parts.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" fill="#f8fafc" font-size="14" font-weight="bold">{esc(nid)}</text>')
        if "dist" in node:
            parts.append(f'<text x="{x}" y="{y + 38}" text-anchor="middle" fill="#cbd5e1" font-size="11">d={esc(node["dist"])}</text>')

    return _svg_close(parts, step.get("state"), height)


def render_step_svg(spec: dict[str, Any], step_index: int = -1) -> str:
    validate_spec(spec)
    kind = str(spec.get("type", "array_pointers"))
    steps = spec["steps"]
    if step_index == -1:
        idx = len(steps) - 1
    elif 0 <= step_index < len(steps):
        idx = step_index
    else:
        raise ValueError(f"--step-index {step_index} out of range (0..{len(steps) - 1})")
    step = steps[idx]
    title = f"{spec.get('title', 'DSA Visual')} (Step {idx + 1}/{len(steps)})"

    if kind in {"array_pointers", "sliding_window"}:
        return _svg_array_or_window(step, kind, title)
    if kind == "stack_queue":
        return _svg_stack_queue(step, title)
    if kind == "dp_table":
        return _svg_dp_table(step, title)
    return _svg_tree_graph(step, title)


def render_interactive_html(spec: dict[str, Any]) -> str:
    validate_spec(spec)
    steps = spec["steps"]
    title = str(spec.get("title", "DSA Interactive Walkthrough"))
    notepad = spec.get("notepad_steps", [])
    svgs = [render_step_svg(spec, i) for i in range(len(steps))]

    frames_json = (
        json.dumps(
            [
                {
                    "svg": svgs[i],
                    "note": str(steps[i].get("note", "")),
                    "state": steps[i].get("state") or {},
                }
                for i in range(len(steps))
            ]
        )
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )
    notepad_html = "".join(f"<li>{esc(item)}</li>" for item in notepad) or "<li>Trace each step using the controls below.</li>"

    rows_html = []
    for i, st in enumerate(steps):
        state_str = ", ".join(f"{k}={v}" for k, v in (st.get("state") or {}).items()) or "-"
        rows_html.append(
            f'<tr data-step="{i}"><td>{i + 1}</td><td>{esc(state_str)}</td><td>{esc(st.get("note", ""))}</td></tr>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline';" />
<title>{esc(title)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background:#020617; color:#e2e8f0; margin:24px; }}
  .wrap {{ max-width:960px; margin:0 auto; display:grid; gap:16px; }}
  .card {{ background:#0f172a; border:1px solid #1e293b; border-radius:12px; padding:16px; }}
  .controls {{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; }}
  button {{ background:#1d4ed8; color:#fff; border:none; border-radius:8px; padding:8px 14px; cursor:pointer; font-weight:600; }}
  button:hover {{ background:#2563eb; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  th, td {{ border-bottom:1px solid #1e293b; padding:8px; text-align:left; }}
  tr.active-row {{ background:#172554; color:#38bdf8; }}
  .stage {{ overflow-x:auto; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="card">
    <h1 style="margin:0 0 8px 0;font-size:20px;">{esc(title)}</h1>
    <div class="controls">
      <button id="prevBtn">Prev</button>
      <button id="playBtn">Play</button>
      <button id="nextBtn">Next</button>
      <button id="resetBtn">Reset</button>
      <label>Speed: <input id="speed" type="range" min="300" max="2000" step="100" value="1000" /></label>
      <span id="counter"></span>
    </div>
  </div>
  <div class="card stage" id="stage"></div>
  <div class="card">
    <h2 style="margin:0 0 8px 0;font-size:16px;">Notepad Steps</h2>
    <ol style="margin:0;padding-left:20px;">{notepad_html}</ol>
  </div>
  <div class="card">
    <h2 style="margin:0 0 8px 0;font-size:16px;">Step-by-Step Trace Table</h2>
    <table><thead><tr><th>Step</th><th>State</th><th>Observation</th></tr></thead><tbody>{"".join(rows_html)}</tbody></table>
  </div>
</div>
<script>
const frames = {frames_json};
let idx = 0, timer = null;
const stage = document.getElementById("stage");
const counter = document.getElementById("counter");
const playBtn = document.getElementById("playBtn");
const speed = document.getElementById("speed");
function render() {{
  stage.innerHTML = frames[idx].svg;
  counter.textContent = "Step " + (idx + 1) + " / " + frames.length;
  document.querySelectorAll("tbody tr").forEach((tr, r) => tr.classList.toggle("active-row", r === idx));
}}
function stop() {{ if (timer) {{ clearInterval(timer); timer = null; playBtn.textContent = "Play"; }} }}
function startTimer() {{
  stop();
  playBtn.textContent = "Pause";
  timer = setInterval(() => {{
    if (idx >= frames.length - 1) {{ stop(); return; }}
    idx += 1; render();
  }}, Number(speed.value));
}}
document.getElementById("prevBtn").onclick = () => {{ stop(); idx = Math.max(0, idx - 1); render(); }};
document.getElementById("nextBtn").onclick = () => {{ stop(); idx = Math.min(frames.length - 1, idx + 1); render(); }};
document.getElementById("resetBtn").onclick = () => {{ stop(); idx = 0; render(); }};
playBtn.onclick = () => {{ if (timer) stop(); else startTimer(); }};
speed.oninput = () => {{ if (timer) startTimer(); }};
render();
</script>
</body>
</html>
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate SVG diagrams and interactive HTML walkthroughs for DSA problems.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--spec", type=Path, help="Path to JSON visual spec")
    src.add_argument("--demo", choices=SUPPORTED_TYPES, help="Generate using a built-in demo spec")
    parser.add_argument("--format", choices=("svg", "html", "both"), default="both")
    parser.add_argument("--out-dir", type=Path, default=Path("./visuals"))
    parser.add_argument("--name", help="Output base filename slug")
    parser.add_argument("--step-index", type=int, default=-1, help="Step index for static SVG (default: final step)")
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.spec:
            if args.spec.is_symlink() or not args.spec.is_file():
                raise FileNotFoundError(f"Spec file not found: {args.spec}")
            spec = json.loads(args.spec.read_text(encoding="utf-8"), parse_constant=_reject_nonfinite)
        else:
            spec = demo_spec(args.demo)

        validate_spec(spec)
        base = slugify(str(args.name or spec.get("title") or "dsa-visual"))
        args.out_dir.mkdir(parents=True, exist_ok=True)
        written: list[str] = []

        if args.format in {"svg", "both"}:
            svg_path = args.out_dir / f"{base}.svg"
            with svg_path.open("w", encoding="utf-8", newline="\n") as fh:
                fh.write(render_step_svg(spec, args.step_index))
            written.append(str(svg_path))

        if args.format in {"html", "both"}:
            html_path = args.out_dir / f"{base}.html"
            with html_path.open("w", encoding="utf-8", newline="\n") as fh:
                fh.write(render_interactive_html(spec))
            written.append(str(html_path))

        print(json.dumps({"status": "ok", "files": written}, indent=2))
        return 0
    except (FileNotFoundError, ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
