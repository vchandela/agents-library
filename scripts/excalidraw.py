"""Build an Excalidraw diagram from Python, and an SVG preview to check it.

Use when the Excalidraw connector is not signed in (references/visuals.md, "How to draw: the tools").

    from excalidraw import D, C
    d = D()
    a = d.box(50, 100, 170, 64, "Customer\nSlack", "exists")   # kinds: exists, new, build, plain
    b = d.box(270, 100, 170, 64, "Pylon", "plain")
    d.arrow(a, b)
    d.step(a, "1a")            # dark step badge for a flow
    d.marker(430, 90, 7)       # red numbered gap marker
    d.save(os.path.expanduser("~/Documents/name.excalidraw"))
    d.svg("preview.svg")

Render the preview before handing the file over:
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --hide-scrollbars \
        --screenshot=$PWD/preview.png --window-size=1400,800 file://$PWD/preview.svg

Boxes carry a name plus a few words. Sentences go in the doc under the picture.
"""
import json, random, html, os

FONT = 2  # Helvetica, matches earlier Vivek diagrams
C = dict(
    ink="#1e1e1e", grey="#6a7380", red="#e03131",
    exists_bg="#d3f9d8", exists="#2f9e44",
    new_bg="#d0ebff", new="#1971c2",
    build_bg="#ffe8cc", build="#e8590c",
    plain_bg="#f8f9fa", plain="#868e96",
)

class D:
    def __init__(s):
        s.els = []; s.n = 0
    def _id(s):
        s.n += 1; return f"e{s.n}"
    def _base(s, t, x, y, w, h, **k):
        e = dict(id=s._id(), type=t, x=x, y=y, width=w, height=h, angle=0,
                 strokeColor=k.get("stroke", C["ink"]), backgroundColor=k.get("bg", "transparent"),
                 fillStyle="solid", strokeWidth=k.get("sw", 2), strokeStyle=k.get("style", "solid"),
                 roughness=1, opacity=100, groupIds=[], frameId=None,
                 roundness={"type": 3} if t == "rectangle" else ({"type": 2} if t in ("arrow", "line") else None),
                 seed=random.randint(1, 2**31), version=1, versionNonce=random.randint(1, 2**31),
                 isDeleted=False, boundElements=[], updated=1, link=None, locked=False)
        s.els.append(e); return e
    def text(s, x, y, txt, size=15, color=None, align="left", container=None, w=None):
        lines = txt.split("\n")
        tw = w or max(len(l) for l in lines) * size * 0.55
        th = len(lines) * size * 1.25
        e = s._base("text", x, y, tw, th, stroke=color or C["ink"])
        e.update(text=txt, originalText=txt, fontSize=size, fontFamily=FONT, textAlign=align,
                 verticalAlign="middle" if container else "top", containerId=container,
                 lineHeight=1.25, autoResize=True)
        return e
    def box(s, x, y, w, h, txt, kind="plain", size=15, style="solid"):
        r = s._base("rectangle", x, y, w, h, stroke=C[kind], bg=C[kind + "_bg"], style=style)
        lines = txt.split("\n"); th = len(lines) * size * 1.25
        t = s.text(x + 6, y + (h - th) / 2, txt, size, align="center", container=r["id"], w=w - 12)
        r["boundElements"].append({"type": "text", "id": t["id"]})
        return r
    def frame(s, x, y, w, h, label, color, size=16):
        r = s._base("rectangle", x, y, w, h, stroke=color, style="dashed", sw=2)
        s.text(x + 12, y + 8, label, size, color)
        return r
    def _edge(r):
        return (r["x"], r["y"], r["width"], r["height"])
    def arrow(s, a, b, label=None, color=None, side=("r", "l"), style="solid", lsize=12, loff=(0, -18)):
        def pt(r, sd):
            x, y, w, h = r["x"], r["y"], r["width"], r["height"]
            return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[sd]
        (x1, y1), (x2, y2) = pt(a, side[0]), pt(b, side[1])
        e = s._base("arrow", x1, y1, x2 - x1, y2 - y1, stroke=color or C["ink"], style=style)
        e.update(points=[[0, 0], [x2 - x1, y2 - y1]], lastCommittedPoint=None,
                 startBinding={"elementId": a["id"], "focus": 0, "gap": 4},
                 endBinding={"elementId": b["id"], "focus": 0, "gap": 4},
                 startArrowhead=None, endArrowhead="arrow", elbowed=False)
        a["boundElements"].append({"type": "arrow", "id": e["id"]})
        b["boundElements"].append({"type": "arrow", "id": e["id"]})
        if label:
            mx, my = (x1 + x2) / 2 + loff[0], (y1 + y2) / 2 + loff[1]
            lines = label.split("\n"); w = max(len(l) for l in lines) * lsize * 0.55
            s.text(mx - w / 2, my, label, lsize, color or C["grey"], align="center", w=w)
        return e
    def marker(s, x, y, n, note=None, nsize=12.5, nw=None):
        e = s._base("ellipse", x, y, 26, 26, stroke=C["red"], bg=C["red"])
        s.text(x + 8 if n < 10 else x + 4, y + 5, str(n), 13, "#ffffff")
        if note:
            s.text(x + 32, y + 2, note, nsize, C["red"], w=nw)
    def legend(s, x, y, items):
        for i, (kind, label) in enumerate(items):
            s._base("rectangle", x, y + i * 26, 18, 18, stroke=C[kind], bg=C[kind + "_bg"])
            s.text(x + 26, y + i * 26 + 1, label, 13, C["grey"])

    def save(s, path):
        json.dump(dict(type="excalidraw", version=2, source="https://excalidraw.com", elements=s.els,
                       appState={"viewBackgroundColor": "#ffffff", "gridSize": None}, files={}),
                  open(path, "w"), indent=1)

    def svg(s, path, pad=30):
        xs = [e["x"] for e in s.els] + [e["x"] + max(e["width"], 0) for e in s.els]
        ys = [e["y"] for e in s.els] + [e["y"] + max(e["height"], 0) for e in s.els]
        x0, y0 = min(xs) - pad, min(ys) - pad
        W, H = max(xs) - x0 + pad, max(ys) - y0 + pad
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="{x0} {y0} {W} {H}">',
               '<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="context-stroke"/></marker></defs>',
               f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="#fff"/>']
        for e in s.els:
            dash = ' stroke-dasharray="8 6"' if e["strokeStyle"] == "dashed" else ""
            st = f'stroke="{e["strokeColor"]}" stroke-width="{e["strokeWidth"]}"{dash}'
            fill = e["backgroundColor"] if e["backgroundColor"] != "transparent" else "none"
            if e["type"] == "rectangle":
                out.append(f'<rect x="{e["x"]}" y="{e["y"]}" width="{e["width"]}" height="{e["height"]}" rx="10" fill="{fill}" {st}/>')
            elif e["type"] == "ellipse":
                out.append(f'<ellipse cx="{e["x"]+e["width"]/2}" cy="{e["y"]+e["height"]/2}" rx="{e["width"]/2}" ry="{e["height"]/2}" fill="{fill}" {st}/>')
            elif e["type"] == "arrow":
                (px, py) = e["points"][-1]
                out.append(f'<line x1="{e["x"]}" y1="{e["y"]}" x2="{e["x"]+px}" y2="{e["y"]+py}" {st} marker-end="url(#ah)"/>')
            elif e["type"] == "text":
                lines = e["text"].split("\n"); fs = e["fontSize"]
                anchor = {"left": "start", "center": "middle"}[e["textAlign"]]
                tx = e["x"] + (e["width"] / 2 if anchor == "middle" else 0)
                for i, l in enumerate(lines):
                    out.append(f'<text x="{tx}" y="{e["y"]+fs*(1+1.25*i)}" font-family="Helvetica" font-size="{fs}" fill="{e["strokeColor"]}" text-anchor="{anchor}">{html.escape(l)}</text>')
        out.append("</svg>")
        open(path, "w").write("\n".join(out))
        return W, H

def step(d, box, label):
    """Dark step badge on a box's top-left corner, so the doc text can say 'step 4a'."""
    x, y = box["x"] - 14, box["y"] - 14
    d._base("ellipse", x, y, 30, 30, stroke=C["ink"], bg=C["ink"])
    d.text(x + (10 if len(label) == 1 else 6), y + 7, label, 13, "#ffffff")
D.step = step
