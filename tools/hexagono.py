"""Genera assets/nen.svg: las seis categorías del Nen convertidas en áreas de trabajo.
Uso: python tools/hexagono.py <ruta de codesite>   (lee de ahí tipografía, íconos y logo)"""
import glob, json, math, re, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SITE = sys.argv[1]
HERE = __file__.replace("\\", "/").rsplit("/", 2)[0]

def find_font():
    for f in glob.glob(SITE + "/.next/**/media/*.woff2", recursive=True):
        t = TTFont(f)
        if "Hanken" in t["name"].getDebugName(1) and "Italic" not in (t["name"].getDebugName(2) or "") and 0xF3 in t.getBestCmap():
            return f
src = find_font()
fonts = {w: instantiateVariableFont(TTFont(src), {"wght": w}) for w in (400, 700)}

def text(s, x, y, size, fill, w=400, anchor="start"):
    f = fonts[w]; cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
    k = size / f["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    total = sum(hmtx[n][0] for n in names) * k
    x -= total * {"start": 0, "middle": .5, "end": 1}[anchor]
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += hmtx[n][0] * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

sprite = open(SITE + "/public/icons/stack.svg", encoding="utf8").read()
colors = json.load(open(SITE + "/src/data/tool-colors.json"))
def icon(i, x, y, s):
    body = re.search(rf'<symbol id="{i}"[^>]*>(.*?)</symbol>', sprite, re.S).group(1)
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s/24:.3f})" fill="{colors[i]}">{body}</g>'

W, H, CX, CY, R = 1280, 720, 640, 360, 192
# orden del diagrama original, en sentido horario desde arriba
T = [
    ("Intensificación", "Backend y datos", ["nodedotjs", "python", "postgresql", "mongodb"], "#4fd06a"),
    ("Transmutación", "Frontend", ["react", "nextdotjs", "typescript", "tailwindcss"], "#b3ccff"),
    ("Materialización", "Diseño y 3D", ["blender", "threedotjs", "figma", "framer"], "#ff9a3c"),
    ("Especialización", "Automatización e IA", ["n8n", "make", "zapier", "claude"], "#ff6b57"),
    ("Manipulación", "Nube y despliegue", ["docker", "githubactions", "cloudflare", "linux"], "#5b8cff"),
    ("Emisión", "Apps móviles", ["flutter", "react", "kotlin", "swift"], "#f5d142"),
]
pts = [(CX + R * math.sin(i * math.pi / 3), CY - R * math.cos(i * math.pi / 3)) for i in range(6)]
hexa = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
D = 9
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Hexágono Nen: {"; ".join(f"{a}, {b}" for a, b, *_ in T)}">',
 f'''<style>
.run{{stroke-dasharray:170 982;animation:run {D}s linear infinite}}
@keyframes run{{to{{stroke-dashoffset:-1152}}}}
.n{{transform-box:fill-box;transform-origin:center;animation:n {D}s ease-out infinite}}
@keyframes n{{0%{{transform:scale(1);opacity:.55}}4%{{transform:scale(2.5);opacity:.9}}22%,100%{{transform:scale(1);opacity:.55}}}}
.a{{transform-box:fill-box;transform-origin:center;animation:a 4.5s ease-in-out infinite}}
@keyframes a{{50%{{transform:scale(1.12);opacity:.95}}}}
.c{{animation:c 3s ease-in-out infinite}}@keyframes c{{50%{{transform:translateY(-6px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs><radialGradient id="g"><stop stop-color="#3fbf5f" stop-opacity=".5"/><stop offset="1" stop-color="#3fbf5f" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" rx="6" fill="#020307"/>''']
for k in (.34, .67):
    o.append(f'<path d="{hexa}" fill="none" stroke="#a0beff" stroke-opacity=".1" transform="translate({CX} {CY}) scale({k}) translate({-CX} {-CY})"/>')
for x, y in pts:
    o.append(f'<path d="M{CX} {CY}L{x:.1f} {y:.1f}" stroke="#a0beff" stroke-opacity=".1"/>')
o.append(f'<path d="{hexa}" fill="none" stroke="#a0beff" stroke-opacity=".28" stroke-width="1.5"/>')
o.append(f'<path class="run" d="{hexa}" fill="none" stroke="#8df0a0" stroke-width="4" stroke-linecap="round"/>')
o.append(f'<circle class="a" cx="{CX}" cy="{CY}" r="150" fill="url(#g)" opacity=".7"/>')
cat = open(SITE + "/../atuq-reel/src/three/logoPaths.ts", encoding="utf8").read()
def paths(n):
    m = re.search(rf"export const {n}\b[^=]*=\s*(.*?);\s*(?:export|$)", cat, re.S).group(1)
    return " ".join(re.findall(r'"([Mm][^"]+)"', m))
s = 150 / 1288
o.append(f'<g class="c"><g transform="translate({CX - 604*s:.1f} {CY - 656*s:.1f}) scale({s:.4f})"><path fill="#eef3ff" d="{paths("BODY")}"/><path fill="#07101c" d="{paths("FEATURES")} {paths("EYES")}"/><path fill="#5b8cff" d="{paths("CODE")}"/></g></g>')
for i, ((x, y), (nen, area, icons, col)) in enumerate(zip(pts, T)):
    o.append(f'<circle class="n" style="animation-delay:{i * D / 6 - D + .3:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{col}" opacity=".55"/><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}"/>')
    S, G = 30, 18; row = 4 * S + 3 * G
    if i in (0, 3):      # arriba y abajo: centrado sobre el vértice
        tx, an = x, "middle"
        ty = y - 106 if i == 0 else y + 50
        ix, iy = x - row / 2, ty + 49
    else:
        right = i in (1, 2)
        tx, an = (x + 40, "start") if right else (x - 40, "end")
        ty = y - 18; ix = tx if right else tx - row; iy = ty + 52
    o.append(text(area, tx, ty, 31, "#eef3ff", 700, an))
    o.append(text(nen, tx, ty + 31, 23, col, 400, an))
    for j, ic in enumerate(icons):
        o.append(icon(ic, ix + j * (S + G), iy, S))
o.append("</svg>")
open(HERE + "/assets/nen.svg", "w", encoding="utf8").write("\n".join(o))
