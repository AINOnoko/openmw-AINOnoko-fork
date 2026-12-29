"""Generate the algorithm flow diagrams as SVG (no external tools).

Usage: python3 gen.py  (writes *.svg next to this file).
Exit 0 on success, 1 if two boxes overlap.
Source of the steps: ../algorithms.md (A1-A9). Keep the labels in step with that file.
"""
import pathlib
import sys
import textwrap
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent
BOX_W, COL_GAP, ROW_GAP, PAD = 250, 80, 34, 30
LINE_H = 17


def layout(rows):
    """Place nodes. Returns dict id -> geometry and the row index of each node."""
    nodes, row_of = {}, {}
    y = PAD + 36
    max_x = 0
    for r, row in enumerate(rows):
        infos = []
        for nid, text, kind, col in row:
            lines = textwrap.wrap(text, 34) or [""]
            h = len(lines) * LINE_H + 22
            w = BOX_W
            if kind == "dec":
                h += 28
                w = BOX_W + 60
            infos.append((nid, lines, kind, col, w, h))
            row_of[nid] = r
        row_h = max(i[5] for i in infos)
        for nid, lines, kind, col, w, h in infos:
            x = PAD + col * (BOX_W + COL_GAP) + (BOX_W + 60 - w) / 2
            top = y + (row_h - h) / 2
            nodes[nid] = dict(x=x, y=top, w=w, h=h, kind=kind, lines=lines)
            max_x = max(max_x, x + w)
        y += row_h + ROW_GAP
    return nodes, row_of, max_x + PAD + 40, y + PAD


def route(a, b, backward):
    acx, acy = a["x"] + a["w"] / 2, a["y"] + a["h"] / 2
    bcx, bcy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    if backward:
        xl = min(a["x"], b["x"]) - 24
        return [(a["x"], acy), (xl, acy), (xl, bcy), (b["x"], bcy)]
    if abs(acx - bcx) < 1:
        return [(acx, a["y"] + a["h"]), (bcx, b["y"])]
    if abs(acy - bcy) < 1:
        if bcx > acx:
            return [(a["x"] + a["w"], acy), (b["x"], bcy)]
        return [(a["x"], acy), (b["x"] + b["w"], bcy)]
    mid = (a["y"] + a["h"] + b["y"]) / 2
    return [(acx, a["y"] + a["h"]), (acx, mid), (bcx, mid), (bcx, b["y"])]


def make(name, title, rows, edges):
    nodes, row_of, width, height = layout(rows)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.0f} {height:.0f}" font-family="sans-serif">',
        '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{PAD}" y="{PAD + 12}" font-size="16" font-weight="bold" fill="#111">{escape(title)}</text>',
    ]
    for src, dst, label in edges:
        pts = route(nodes[src], nodes[dst], row_of[dst] <= row_of[src])
        d = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        out.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.6" marker-end="url(#ah)"/>')
        if label:
            lx, ly = pts[0][0] + 6, pts[0][1] - 6
            if len(pts) == 2 and abs(pts[0][0] - pts[1][0]) < 1:
                ly = (pts[0][1] + pts[1][1]) / 2
            out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="12" fill="#555">{escape(label)}</text>')
    for n in nodes.values():
        x, y0, w, h = n["x"], n["y"], n["w"], n["h"]
        if n["kind"] == "dec":
            cx, cy = x + w / 2, y0 + h / 2
            pts = f"{cx:.1f},{y0:.1f} {x + w:.1f},{cy:.1f} {cx:.1f},{y0 + h:.1f} {x:.1f},{cy:.1f}"
            out.append(f'<polygon points="{pts}" fill="#fff7e0" stroke="#8a6d00" stroke-width="1.4"/>')
        elif n["kind"] == "end":
            out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" '
                       'fill="#e8f1ff" stroke="#2f5d9e" stroke-width="1.4"/>')
        else:
            out.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" '
                       'fill="#f7f7f7" stroke="#555" stroke-width="1.2"/>')
        ty = y0 + (h - len(n["lines"]) * LINE_H) / 2 + LINE_H - 3
        for i, line in enumerate(n["lines"]):
            out.append(f'<text x="{x + w / 2:.1f}" y="{ty + i * LINE_H:.1f}" font-size="13" '
                       f'text-anchor="middle" fill="#111">{escape(line)}</text>')
    out.append("</svg>")
    (OUT / name).write_text("\n".join(out) + "\n", encoding="utf-8")
    return nodes


def overlaps(nodes):
    items = list(nodes.items())
    for i, (ida, a) in enumerate(items):
        for idb, b in items[i + 1:]:
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and \
               a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]:
                return f"{ida} overlaps {idb}"
    return None


# Each row: list of (id, text, kind, col). kind: box | dec (decision) | end (terminal).
# Each edge: (from, to, label). An edge to a node in the same or an earlier row is drawn as a loop on the left.
DIAGRAMS = {
    "A1-frame-loop.svg": ("A1. Frame loop (once per frame)", [
        [("a1", "Poll input and window events", "box", 0)],
        [("a2", "Update game state (unchanged by this renderer)", "box", 0)],
        [("a3", "Build scene description: camera, lights, render items", "box", 0)],
        [("a4", "Select LOD per chunk (A2)", "box", 0)],
        [("a5", "Depth pre-pass (depth for clusters and early-z)", "box", 0)],
        [("a6", "Request and retire chunks (A3)", "box", 0)],
        [("a7", "Cull render items against the camera frustum", "box", 0)],
        [("a8", "Sort and batch visible items (A5)", "box", 0)],
        [("a9", "Build the frame graph (A4)", "box", 0)],
        [("a10", "Execute the frame graph: record command buffers", "box", 0)],
        [("a11", "UI pass: draw the windows (A7)", "box", 0)],
        [("a12", "Submit, present, advance frame index", "box", 0)],
    ], [("a1", "a2", ""), ("a2", "a3", ""), ("a3", "a4", ""), ("a4", "a5", ""), ("a5", "a6", ""),
        ("a6", "a7", ""), ("a7", "a8", ""), ("a8", "a9", ""), ("a9", "a10", ""), ("a10", "a11", ""),
        ("a11", "a12", ""), ("a12", "a1", "next frame")]),

    "A2-lod-selection.svg": ("A2. LOD selection per chunk (every visible chunk, every frame)", [
        [("s", "Distance d from camera to chunk bounds", "box", 0)],
        [("d1", "Camera inside chunk (d <= 0)?", "dec", 0), ("l0", "Level 0; store as L_prev", "end", 1)],
        [("e", "error_px = e * H / (2 d tan(fov/2))", "box", 0)],
        [("t", "Target = coarsest level with error_px <= T_fine", "box", 0)],
        [("d2", "Target finer than L_prev?", "dec", 0)],
        [("f", "Go finer only if error_px(L_prev) > T_fine (1 + h)", "box", 1),
         ("c", "Go coarser only if error_px(L_prev) < T_coarse", "box", 2)],
        [("L", "L = chosen level; store as L_prev", "box", 0)],
    ], [("s", "d1", ""), ("d1", "e", "no"), ("d1", "l0", "yes"), ("e", "t", ""), ("t", "d2", ""),
        ("d2", "f", "yes"), ("d2", "c", "no"), ("f", "L", ""), ("c", "L", "")]),

    "A3-chunk-streaming.svg": ("A3. Chunk streaming (renderer, background loader, per-frame upload budget)", [
        [("w", "A2 gives the wanted level L for each chunk", "box", 0)],
        [("ld", "L already loaded?", "dec", 0), ("u", "Mark used this frame; next chunk", "end", 1)],
        [("q", "Add (chunk, L) to request queue; priority = error_px", "box", 0)],
        [("lt", "Loader thread: read vfs, nif, esm; build meshes", "box", 0)],
        [("h", "Hand finished data to the render thread (queue)", "box", 0)],
        [("up", "Upload within the per-frame budget", "box", 0)],
        [("bd", "Budget used up?", "dec", 0), ("kq", "Keep rest queued for next frame", "end", 1)],
        [("nx", "Take next request", "box", 0)],
        [("un", "Unload chunks unused for N frames when memory is over limit (oldest first)", "box", 0)],
    ], [("w", "ld", ""), ("ld", "q", "no"), ("ld", "u", "yes"), ("q", "lt", ""), ("lt", "h", ""),
        ("h", "up", ""), ("up", "bd", ""), ("bd", "nx", "no"), ("nx", "up", "loop"),
        ("bd", "kq", "yes"), ("kq", "un", "")]),

    "A4-frame-graph.svg": ("A4. Frame graph: build and execute", [
        [("p", "Collect passes enabled for this frame", "box", 0)],
        [("pr", "Prune passes whose outputs nobody reads (log them)", "box", 0)],
        [("dg", "Build dependency graph: A -> B if B reads what A writes", "box", 0)],
        [("cy", "Cycle in the graph?", "dec", 0), ("er", "Report pass names; stop", "end", 1)],
        [("ts", "Topological sort: execution order", "box", 0)],
        [("lt", "Lifetime of each transient: first write to last read", "box", 0)],
        [("al", "Allocate transients; reuse memory where lifetimes do not overlap", "box", 0)],
        [("br", "For each pass: insert barriers from declared access", "box", 0)],
        [("rc", "Record pass commands", "box", 0)],
        [("im", "Imported resources (swapchain, persistent) keep their state", "box", 0)],
    ], [("p", "pr", ""), ("pr", "dg", ""), ("dg", "cy", ""), ("cy", "er", "yes"), ("cy", "ts", "no"),
        ("ts", "lt", ""), ("lt", "al", ""), ("al", "br", ""), ("br", "rc", ""), ("rc", "im", "")]),

    "A5-sorting-batching.svg": ("A5. Draw sorting and batching", [
        [("v", "Visible render items (after culling)", "box", 0)],
        [("sp", "Split by pass: opaque, alpha-tested, transparent, sky", "box", 0)],
        [("op", "Opaque: sort by (pipeline, material, mesh, depth front-to-back)", "box", 0),
         ("tr", "Transparent: sort back-to-front; keep order where overlapping", "box", 1)],
        [("bt", "Batch consecutive items with same pipeline and mesh buffer", "box", 0),
         ("te", "One draw per item (order kept)", "box", 1)],
        [("ins", "Same material and transform not needed per item?", "dec", 0)],
        [("i1", "One instanced draw (instance buffer)", "box", 1), ("i2", "One draw per batch", "box", 2)],
        [("em", "Emit draw list", "end", 0)],
    ], [("v", "sp", ""), ("sp", "op", ""), ("sp", "tr", ""), ("op", "bt", ""), ("tr", "te", ""),
        ("bt", "ins", ""), ("ins", "i1", "yes"), ("ins", "i2", "no"), ("i1", "em", ""), ("i2", "em", ""),
        ("te", "em", "")]),

    "A6-shader-pack-loading.svg": ("A6. Shader pack loading (all checks before any GPU work)", [
        [("m", "Read pack.toml", "box", 0)],
        [("ok", "Manifest parses?", "dec", 0), ("e1", "Report file:line; stop", "end", 1)],
        [("fx", "Check that each pass's shader files exist", "box", 0)],
        [("io", "Check inputs: written by an earlier pass or a known engine resource", "box", 0)],
        [("un", "Check uniforms: name exists and type matches", "box", 0)],
        [("all", "All checks pass?", "dec", 0), ("e2", "Report every error; stop", "end", 1)],
        [("cc", "Compile with shaderc (GLSL to SPIR-V); cache by source hash", "box", 0)],
        [("ce", "Compile error?", "dec", 0), ("e3", "Report file:line; stop", "end", 1)],
        [("pl", "Create pipelines; register pack as active", "box", 0)],
        [("dw", "Debug build only: watch files; on change, start again", "box", 0)],
    ], [("m", "ok", ""), ("ok", "fx", "yes"), ("ok", "e1", "no"), ("fx", "io", ""), ("io", "un", ""),
        ("un", "all", ""), ("all", "cc", "yes"), ("all", "e2", "no"), ("cc", "ce", ""), ("ce", "pl", "no"),
        ("ce", "e3", "yes"), ("pl", "dw", ""), ("dw", "m", "change")]),

    "A7a-ui-window-load.svg": ("A7a. UI: window load", [
        [("r", "Read window HTML and theme CSS", "box", 0)],
        [("c", "litehtml: document::createFromString(html, container)", "box", 0)],
        [("rn", "document->render(available width)", "box", 0)],
        [("b", "Controller binds data to text nodes and attributes by id", "box", 0)],
        [("ok", "Ready", "end", 0)],
    ], [("r", "c", ""), ("c", "rn", ""), ("rn", "b", ""), ("b", "ok", "")]),

    "A7b-ui-frame.svg": ("A7b. UI: each frame", [
        [("dy", "Window dirty (data or size changed)?", "dec", 0), ("bi", "Bind changed values; render() again", "box", 1)],
        [("dr", "draw(): litehtml calls document_container per box, text run and image", "box", 0)],
        [("qd", "uirender: boxes to quads; text runs to glyph quads from the atlas", "box", 0)],
        [("up", "UI pass in the frame graph: clipped, blended quads", "end", 0)],
    ], [("dy", "dr", "no"), ("dy", "bi", "yes"), ("bi", "dr", ""), ("dr", "qd", ""), ("qd", "up", "")]),

    "A7c-ui-input.svg": ("A7c. UI: input", [
        [("ev", "Mouse or key event from the window", "box", 0)],
        [("lt", "litehtml on_mouse_over / on_lbutton_down / on_lbutton_up / on_lbutton_double_click / "
                "on_mouse_leave (each returns a redraw flag)", "box", 0)],
        [("ht", "Hit test in our code (litehtml has no findElementAt)", "box", 0)],
        [("hit", "Element found?", "dec", 0), ("gm", "Pass event to the game (camera, world)", "end", 1)],
        [("ac", "Focus or activate; controller handles the action", "box", 0)],
    ], [("ev", "lt", ""), ("lt", "ht", ""), ("ht", "hit", ""), ("hit", "ac", "yes"), ("hit", "gm", "no")]),

    "A8-settings-propagation.svg": ("A8. Settings change propagation (between frames only)", [
        [("u", "User changes a value in the settings window", "box", 0)],
        [("s", "Write value to the settings store", "box", 0)],
        [("k", "Collect changed keys for this frame", "box", 0)],
        [("r", "Key affects the renderer?", "dec", 0), ("rr", "Renderer reads new value on next frame", "end", 1)],
        [("w", "Key affects a window?", "dec", 0), ("wd", "Window marks itself dirty", "end", 1)],
        [("n", "Nothing else to do", "end", 0)],
        [("rs", "Keys that need a restart say so in the window; nothing changes silently", "box", 0)],
    ], [("u", "s", ""), ("s", "k", ""), ("k", "r", ""), ("r", "rr", "yes"), ("r", "w", "no"),
        ("w", "wd", "yes"), ("w", "n", "no"), ("n", "rs", "")]),

    "A9-texture-conversion.svg": ("A9. Texture set conversion (tools/texconv)", [
        [("ix", "Index image files by lowercase stem", "box", 0)],
        [("mp", "Read mapping file (if given)", "box", 0)],
        [("ml", "Material list = stems without a role suffix", "box", 0)],
        [("em", "List empty?", "dec", 0), ("e1", "Error: no textures; exit 1", "end", 1)],
        [("sl", "For each material: resolve slots (mapping first, then suffixes)", "box", 0)],
        [("bf", "Base found?", "dec", 0), ("sk", "Error: skip this material", "end", 1)],
        [("ld", "Load base; size limited by --max-size", "box", 0)],
        [("ro", "albedo = RGB; opacity = alpha if any < 255; normal = bump RGB", "box", 0)],
        [("rm", "roughness = 255 - gloss (else 0.8); metallic 0.0; ao from dark map (else 1.0)", "box", 0)],
        [("ex", "emissive, detail, decal copied if present; height, subsurface, porosity from mapping only", "box", 0)],
        [("dr", "Dry run?", "dec", 0), ("pl", "Print plan; write nothing", "end", 1)],
        [("wr", "Write one PNG per role and material.toml", "box", 0)],
        [("mo", "More materials?", "dec", 0)],
        [("wn", "Warnings: role files without a base texture", "box", 0)],
        [("ex2", "Exit 0 if no errors, else 1", "end", 0)],
    ], [("ix", "mp", ""), ("mp", "ml", ""), ("ml", "em", ""), ("em", "e1", "yes"), ("em", "sl", "no"),
        ("sl", "bf", ""), ("bf", "sk", "no"), ("bf", "ld", "yes"), ("ld", "ro", ""), ("ro", "rm", ""),
        ("rm", "ex", ""), ("ex", "dr", ""), ("dr", "pl", "yes"), ("dr", "wr", "no"), ("wr", "mo", ""),
        ("pl", "mo", ""), ("sk", "mo", ""), ("mo", "wn", "no"), ("wn", "ex2", "")]),
}


from diagrams_math import MATH_DIAGRAMS  # noqa: E402  (algorithms-and-math, M1-M10)
DIAGRAMS.update(MATH_DIAGRAMS)


def main():
    bad = []
    for fname, (title, rows, edges) in DIAGRAMS.items():
        nodes = make(fname, title, rows, edges)
        problem = overlaps(nodes)
        if problem:
            bad.append(f"{fname}: {problem}")
    for b in bad:
        print(b, file=sys.stderr)
    print(f"wrote {len(DIAGRAMS)} diagrams to {OUT}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
