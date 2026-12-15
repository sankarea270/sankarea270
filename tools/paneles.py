"""Genera los paneles SVG animados del perfil: habilidades, stack, proyectos y contribuciones.
Uso: python tools/paneles.py <ruta de codesite>
Lee de codesite la tipografía, los íconos, el logo y las capturas; las contribuciones, de GitHub (gh)."""
import base64, glob, io, json, math, re, subprocess, sys
from PIL import Image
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

BG = "#0d1117"  # fondo del tema oscuro de GitHub: los paneles se funden con la página
W, H, CX, CY, R = 1280, 800, 640, 432, 192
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
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Mis habilidades: {"; ".join(f"{b}" for a, b, *_ in T)}">',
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
<rect width="{W}" height="{H}" fill="{BG}"/>''']
o.append(text("Mis habilidades", 64, 84, 54, "#eef3ff", 700))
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
o.append(f'<g class="c"><g transform="translate({CX - 604*s:.1f} {CY - 656*s:.1f}) scale({s:.4f})"><path fill="#eef3ff" d="{paths("BODY")}"/><path fill="#0d1117" d="{paths("FEATURES")} {paths("EYES")}"/><path fill="#5b8cff" d="{paths("CODE")}"/></g></g>')
for i, ((x, y), (nen, area, icons, col)) in enumerate(zip(pts, T)):
    o.append(f'<circle class="n" style="animation-delay:{i * D / 6 - D + .3:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{col}" opacity=".55"/><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}"/>')
    S, G = 30, 18; row = 4 * S + 3 * G
    if i in (0, 3):      # arriba y abajo: centrado sobre el vértice
        tx, an = x, "middle"
        ty = y - 78 if i == 0 else y + 50
        ix, iy = x - row / 2, ty + 20
    else:
        right = i in (1, 2)
        tx, an = (x + 40, "start") if right else (x - 40, "end")
        ty = y - 8; ix = tx if right else tx - row; iy = ty + 22
    o.append(text(area, tx, ty, 31, "#eef3ff", 700, an))
    for j, ic in enumerate(icons):
        o.append(icon(ic, ix + j * (S + G), iy, S))
o.append("</svg>")
open(HERE + "/assets/habilidades.svg", "w", encoding="utf8").write("\n".join(o))


def save(name, parts):
    open(f"{HERE}/assets/{name}.svg", "w", encoding="utf8").write("\n".join(parts))

def width(s, size, w=400):
    f = fonts[w]; cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
FADE = f'''<linearGradient id="f"><stop stop-color="{BG}"/><stop offset=".12" stop-color="{BG}" stop-opacity="0"/><stop offset=".88" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>'''

# ------------------------------ stack en movimiento ------------------------------
seen, tools = set(), []
for g in json.load(open(SITE + "/src/data/tools.json", encoding="utf8"))["groups"]:
    for t in g["items"]:
        if t["name"] not in seen:
            seen.add(t["name"]); tools.append(t)
third = math.ceil(len(tools) / 3)
rows = [tools[k * third:(k + 1) * third] for k in range(3)]
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 330" role="img" aria-label="Tecnologías: {", ".join(t["name"] for t in tools)}">']
css, defs, body = [], [FADE], []
for k, row in enumerate(rows):
    x, parts = 0, []
    for t in row:
        parts.append(icon(t["icon"], x, -30, 40) + text(t["name"], x + 56, 1, 32, "#b1bcd3"))
        x += 56 + width(t["name"], 32) + 68
    defs.append(f'<g id="r{k}">{"".join(parts)}</g>')
    a, b = (0, -x) if k % 2 == 0 else (-x, 0)
    css.append(f".m{k}{{animation:m{k} {x / 46:.0f}s linear infinite}}@keyframes m{k}{{from{{transform:translateX({a:.1f}px)}}to{{transform:translateX({b:.1f}px)}}}}")
    copies = "".join(f'<use href="#r{k}" x="{x * c:.1f}"/>' for c in range(math.ceil(W / x) + 1))
    body.append(f'<g transform="translate(0 {78 + k * 94})"><g class="m{k}">{copies}</g></g>')
save("stack", o + [f"<style>{''.join(css)}{REDUCE}</style><defs>{''.join(defs)}</defs><rect width=\"{W}\" height=\"330\" fill=\"{BG}\"/>"] + body + [f'<rect width="{W}" height="330" fill="url(#f)"/></svg>'])

# ------------------------------ proyectos ------------------------------
def shot(path):
    im = Image.open(f"{SITE}/public/projects/{path}.webp").convert("RGB")
    h = round(im.width * 520 / 860)
    im = im.crop((0, 0, im.width, min(h, im.height))).resize((1032, 624), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "JPEG", quality=80, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()

def project(name, title, lines, tags, shots, heading=None):
    top = 130 if heading else 20
    h = top + 520
    n, dur = len(shots), 5 * len(shots)
    a, b = 100 / n, 100 * .9 / dur
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{title}. {" ".join(lines)}">',
      f"""<style>.s{{opacity:0;animation:s {dur}s linear infinite}}.s0{{opacity:1}}
@keyframes s{{0%{{opacity:0}}{b:.1f}%{{opacity:1}}{a + b:.1f}%{{opacity:1}}{a + 2 * b:.1f}%,100%{{opacity:0}}}}
.z{{transform-origin:860px {top + 260}px;animation:z 20s ease-in-out infinite}}@keyframes z{{50%{{transform:scale(1.06)}}}}{REDUCE}</style>
<defs><linearGradient id="l"><stop stop-color="{BG}"/><stop offset=".5" stop-color="{BG}" stop-opacity=".25"/><stop offset=".62" stop-color="{BG}" stop-opacity="0"/><stop offset=".9" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="v" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset=".16" stop-color="{BG}" stop-opacity="0"/><stop offset=".8" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<clipPath id="c"><rect x="420" y="{top}" width="860" height="520"/></clipPath></defs><rect width="{W}" height="{h}" fill="{BG}"/>""",
      '<g clip-path="url(#c)"><g class="z">']
    # la primera captura queda fija debajo: nunca se ve un hueco entre fundidos
    o.append(f'<image href="{shot(shots[0])}" x="420" y="{top}" width="860" height="520"/>')
    for k, p in enumerate(shots[1:], 1):
        o.append(f'<image class="s" style="animation-delay:{k * 5 - dur}s" href="{shot(p)}" x="420" y="{top}" width="860" height="520"/>')
    o.append(f'</g></g><rect x="419" y="{top - 1}" width="862" height="522" fill="url(#l)"/><rect x="419" y="{top - 1}" width="862" height="522" fill="url(#v)"/><rect x="420" y="{top}" width="860" height="520" fill="none" stroke="{BG}" stroke-width="10"/>')
    if heading: o.append(text(heading, 64, 84, 54, "#eef3ff", 700))
    y = top + 190
    o.append(text(title, 64, y, 46, "#eef3ff", 700))
    for k, l in enumerate(lines): o.append(text(l, 64, y + 52 + k * 38, 27, "#c3cde2"))
    o.append(text(tags, 64, y + 52 + len(lines) * 38 + 22, 23, "#8fb0ff"))
    save(name, o + ["</svg>"])

project("ladera", "Ladera", ["Tienda de café con", "recorrido inmersivo", "y objetos 3D."], "React, Three.js, GSAP", ["ladera/cafeteria", "ladera/grano", "ladera/origen"], "Mis proyectos")
project("forge", "Forge Fitness", ["Web de gimnasio donde el", "scroll mueve la cámara."], "React, GSAP, video web", ["forge/inicio", "forge/zonas", "forge/recorrido"])

# ------------------------------ contribuciones en 3D ------------------------------
q = '{user(login:"sankarea270"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}'
cal = json.loads(subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, check=True).stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [(w, d["weekday"], d["contributionCount"], d["date"]) for w, wk in enumerate(cal["weeks"]) for d in wk["contributionDays"]]
peak = max(d[2] for d in days) or 1
MES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
PAL = [("#1b2333", "#131a27", "#161e2d"), ("#2c5bd6", "#1a3787", "#2248ab"), ("#5b8cff", "#3358b0", "#4470d6"), ("#4fd06a", "#2a7a3c", "#38a250"), ("#ffb45c", "#a9661f", "#d58733")]
WX, WY, DX, DY, H = 19.6, -4.4, 9.5, 10.5, 560       # avance por semana y por día
def P(w, d, z=0): return 64 + w * WX + d * DX, 425 + w * WY + d * DY - z
def poly(pts, c): return f'<path fill="{c}" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z"/>'
total = cal["totalContributions"]
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Mis contribuciones: {total} en el último año">',
     f"<style>.b{{animation:b 7s ease-in-out infinite}}@keyframes b{{0%,30%,100%{{transform:none}}12%{{transform:translateY(-12px)}}}}{REDUCE}</style><rect width=\"{W}\" height=\"{H}\" fill=\"{BG}\"/>",
     text("Mis contribuciones", 64, 84, 54, "#eef3ff", 700), text(f"{total} en un año, hasta el {int(days[-1][3][8:])} {MES[int(days[-1][3][5:7]) - 1]} {days[-1][3][:4]}", 64, 134, 30, "#c3cde2")]
g = .86
for w, d, n, date in sorted(days, key=lambda q: (q[1], -q[0])):
    lv = 0 if n == 0 else 1 if n < 3 else 2 if n < 6 else 3 if n < 11 else 4
    z = 4 if n == 0 else 16 + 150 * math.sqrt(n / peak)
    top, left, right = PAL[lv]
    A, B, C, D = P(w, d), P(w + g, d), P(w + g, d + g), P(w, d + g)
    up = lambda p: (p[0], p[1] - z)
    col = poly([A, D, up(D), up(A)], right) + poly([D, C, up(C), up(D)], left) + poly([up(A), up(B), up(C), up(D)], top)
    o.append(f'<g class="b" style="animation-delay:{w * .07 - 7:.2f}s">{col}</g>' if n else col)
last = None
for w, d, n, date in days:
    m = int(date[5:7])
    if d == 0 and m != last and w < 51:
        if last is not None:
            x, y = P(w, 7.9); o.append(text(MES[m - 1], x, y + 14, 21, "#8b97b3"))
        last = m
save("contribuciones", o + ["</svg>"])
