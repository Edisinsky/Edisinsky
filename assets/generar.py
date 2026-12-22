"""Genera los SVG animados del README.

Uso: python assets/generar.py <archivo-latin-wdth-normal.woff2> <geist-mono-latin-wght-normal.woff2>
Las fuentes son Archivo y Geist Mono (OFL, @fontsource-variable). Los textos salen como trazos
porque GitHub no carga fuentes externas dentro de una imagen.
iconos.json: marcas de Simple Icons (CC0) e iconos de Lucide (ISC).
Sin animación (prefers-reduced-motion) cada SVG muestra su estado final.
"""
import json
import math
import random
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

BG, PANEL, FG, MUTED, LINE, OK, BAD = (
    "#17163A", "#22214F", "#F1F0FA", "#ADAADB", "#4A4885", "#C6F24E", "#FF8A66")
AMBAR, CORAL, ROSA, VIOLETA, CIAN, MENTA, LIMA = (
    "#FFC247", "#FF7A5C", "#FF6FB5", "#A78BFF", "#4FD8F0", "#4BE3A4", "#C6F24E")
COLORES = (AMBAR, CORAL, ROSA, VIOLETA, CIAN, MENTA)


def tema(bg, panel, line, ok, muted="#C9C6E8", bad="#FF6B6B"):
    return {"BG": bg, "PANEL": panel, "LINE": line, "OK": ok, "MUTED": muted, "BAD": bad}


SALIDA = Path(__file__).parent
ICONOS = json.loads((SALIDA / "iconos.json").read_text(encoding="utf-8"))


def icono(nombre, x, y, t, color):
    """Icono de Lucide de lado t, con la esquina superior izquierda en x,y."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({t / 24:.3f})" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONOS["lucide"][nombre]}</g>')


def marca(nombre, x, y, t, color):
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({t / 24:.3f})" fill="{color}" d="{ICONOS["marcas"][nombre]}"/>'


class Letra:
    def __init__(self, ruta, **ejes):
        self.f = instantiateVariableFont(TTFont(ruta), ejes)
        self.gs, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def ancho(self, s, t):
        return sum(self.gs[self.cmap[ord(c)]].width for c in s) * t / self.upm

    def glifos(self, s, x, y, t, ancla="start"):
        """[(x, path)] de cada letra, ya en su sitio."""
        k = t / self.upm
        x -= {"start": 0, "middle": .5, "end": 1}[ancla] * self.ancho(s, t)
        out = []
        for c in s:
            g = self.gs[self.cmap[ord(c)]]
            pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.0f}")
            g.draw(pen)
            if pen.getCommands():
                out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}"/>')
            x += g.width * k
        return out


class Lienzo:
    """Un SVG con una línea de tiempo en bucle de `dur` segundos."""

    def __init__(self, w, h, titulo, dur, cab=None, luces=None):
        self.w, self.h, self.titulo, self.dur = w, h, titulo, dur
        self.cab, self.luces = cab, luces or (OK, VIOLETA)
        self.css, self.el, self.n = [], [], 0

    def add(self, s):
        self.el.append(s)

    def texto(self, s, x, y, t=24, color=FG, ancla="start", fuente=None, clase=""):
        c = f' class="{clase}"' if clase else ""
        self.add(f'<g fill="{color}"{c}>{"".join((fuente or TXT).glifos(s, x, y, t, ancla))}</g>')

    def anim(self, pasos, ease="cubic-bezier(.77,0,.175,1)", base=""):
        """pasos: [(segundo, css)]. Mantiene el primer y último valor en los extremos."""
        self.n += 1
        c = f"a{self.n}"
        pasos = [(0, pasos[0][1])] * (pasos[0][0] > 0) + pasos
        if pasos[-1][0] < self.dur:
            pasos = pasos + [(self.dur, pasos[-1][1])]
        kf = "".join(f"{100 * t / self.dur:.2f}%{{{v}}}" for t, v in pasos)
        self.css.append(f"@keyframes {c}{{{kf}}}.{c}{{{base}animation:{c} {self.dur}s {ease} infinite}}")
        return c

    def visible(self, tramos, fade=.25, final=1):
        """Opacidad 1 en cada tramo (desde, hasta); `final` es el valor sin animación."""
        p = [(0, "opacity:0")]
        for a, b in tramos:
            p += [(a, "opacity:0"), (a + fade, "opacity:1"), (b, "opacity:1"), (min(b + fade, self.dur), "opacity:0")]
        return self.anim(p, "ease-out", f"opacity:{final};")

    def pulso(self, d, t0, t1, color=OK, largo=16):
        """Un paquete que recorre el trazo d entre t0 y t1. Oculto sin animación."""
        c = self.anim([(t0, f"stroke-dashoffset:{largo};opacity:1"), (t1, "stroke-dashoffset:-100;opacity:1"),
                       (t1 + .01, "stroke-dashoffset:-100;opacity:0")], base="opacity:0;")
        self.add(f'<path class="{c}" d="{d}" pathLength="100" fill="none" stroke="{color}" stroke-width="6" '
                 f'stroke-linecap="butt" stroke-dasharray="{largo} 300" stroke-dashoffset="{largo}"/>')

    def cable(self, d, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="3" {extra}/>')

    def nodo(self, x, y, w, h, s, ico, tramos=(), t=24, final=0, arriba=False, tono=None):
        """Caja centrada en x,y con icono (a la izquierda o arriba) que se enciende en cada tramo (desde, hasta, color)."""
        r = f'x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="12"'
        if arriba:
            ti, xi, yi, xt, yt = 34, x - 17, y - h / 2 + 12, x, y + h / 2 - 15
        else:
            ti = 26
            xi = x - (TXT.ancho(s, t) + ti + 9) / 2
            yi, xt, yt = y - ti / 2, x + (ti + 9) / 2, y + t * .35

        def dentro(ci, ct):
            return icono(ico, xi, yi, ti, ci) + f'<g fill="{ct}">{"".join(TXT.glifos(s, xt, yt, t, "middle"))}</g>'
        self.add(f'<rect {r} fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>{dentro(tono or OK, FG)}')
        for a, b, color in tramos:
            c = self.visible([(a, b)], final=final)
            self.add(f'<g class="{c}"><rect {r} fill="{color}"/>{dentro(BG, BG)}</g>')

    def chispas(self, x, y, t, radio=70, n=12):
        """Confeti que sale de x,y en el segundo t."""
        for i in range(n):
            a = 2 * math.pi * i / n + .2
            dx, dy = radio * math.cos(a) * (1.5 if i % 2 else 1), radio * math.sin(a) * (.8 if i % 2 else .6)
            c = self.anim([(t, "opacity:0;transform:translate(0,0)"), (t + .05, "opacity:1;transform:translate(0,0)"),
                           (t + .7, f"opacity:1;transform:translate({dx:.0f}px,{dy:.0f}px)"),
                           (t + 1.1, f"opacity:0;transform:translate({dx:.0f}px,{dy + 14:.0f}px)")],
                          "cubic-bezier(.23,1,.32,1)", "opacity:0;")
            self.add(f'<rect class="{c}" x="{x - 4}" y="{y - 4}" width="9" height="9" rx="2" fill="{COLORES[i % 6]}"/>')

    def guardar(self, nombre):
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        cuerpo, h = "".join(self.el), self.h
        if self.cab:
            ico, s = self.cab
            h += 72
            cuerpo = (f'<rect x="24" y="22" width="52" height="52" rx="14" fill="{OK}"/>{icono(ico, 35, 33, 30, BG)}'
                      f'<g fill="{FG}">{"".join(TIT.glifos(s, 94, 58, 28))}</g><g transform="translate(0 72)">{cuerpo}</g>')
        a, b = self.luces
        fondo = (f'<defs><clipPath id="borde"><rect width="{self.w}" height="{h}" rx="20"/></clipPath>'
                 + "".join(f'<radialGradient id="luz{i}"><stop stop-color="{c}" stop-opacity=".34"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                           for i, c in enumerate((a, b)))
                 + f'</defs><g clip-path="url(#borde)"><rect width="{self.w}" height="{h}" fill="{BG}"/>'
                 f'<ellipse cx="{self.w}" cy="0" rx="430" ry="{h * .9:.0f}" fill="url(#luz0)"/>'
                 f'<ellipse cx="0" cy="{h}" rx="430" ry="{h * .9:.0f}" fill="url(#luz1)"/></g>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{h}" viewBox="0 0 {self.w} {h}" role="img">'
               f'<title>{self.titulo}</title><style>{css}</style>{fondo}{cuerpo}</svg>')
        (SALIDA / nombre).write_text(svg, encoding="utf-8")
        print(nombre, len(svg) // 1024, "KB")


def huella(cx, cy, n, paso, rnd):
    """Crestas de una huella: arcos concéntricos con patas y cortes. Devuelve listas de puntos."""
    trazos = []
    for i in range(n):
        r = paso * (i + .6)
        alto = 1.18 * r
        pata = 122 * math.sqrt(1 - (r / 126) ** 2)
        pts = []
        for k in range(41):  # arco superior
            a = math.pi + math.pi * k / 40
            pts.append((r * math.cos(a), alto * math.sin(a)))
        izq = [(-r - .02 * r * s, pata * s) for s in (1, .8, .6, .4, .2)]
        der = [(r + .02 * r * s, pata * s) for s in (.2, .4, .6, .8, 1)]
        pts = [(cx + x + 2.2 * math.sin(y / 17 + i), cy + y) for x, y in izq + pts + der]
        ini = 0
        while ini < len(pts) - 3:
            fin = min(len(pts), ini + rnd.randint(13, 30))
            if len(pts) - fin < 6:
                fin = len(pts)
            trazos.append(pts[ini:fin])
            ini = fin + 1
    return trazos


def curva(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def portada():
    L = Lienzo(900, 340, "Eddy Castro, Software Engineer", 7, luces=(ROSA, CIAN))
    ease = "cubic-bezier(.23,1,.32,1)"
    L.css.append(f"@keyframes sube{{from{{opacity:0;transform:translateY(46px)}}}}.s{{animation:sube .9s {ease} backwards}}")
    L.css.append("@keyframes deriva{to{transform:translate(30px,30px)}}.d{animation:deriva 5s linear infinite}")
    L.add(f'<defs><pattern id="p" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.6" fill="{LINE}"/></pattern>'
          f'<clipPath id="m"><rect width="900" height="340" rx="20"/></clipPath>'
          f'<linearGradient id="arco" gradientUnits="userSpaceOnUse" x1="610" y1="40" x2="820" y2="290">'
          + "".join(f'<stop offset="{i / 5}" stop-color="{c}"/>' for i, c in enumerate(COLORES))
          + f'</linearGradient></defs>'
          f'<g clip-path="url(#m)"><rect class="d" x="-30" y="-30" width="960" height="400" fill="url(#p)" opacity=".55"/></g>')
    for i, p in enumerate(TIT.glifos("Eddy", 56, 128, 92) + TIT.glifos("Castro", 56, 216, 92)):
        L.add(f'<g class="s" fill="{FG}" style="animation-delay:{.15 + i * .06:.2f}s">{p}</g>')
    L.texto("Software Engineer", 58, 268, 32, AMBAR, clase="s r1")
    # la línea final rota entre tres frases
    for i, f in enumerate(("Del requerimiento al servidor en producción", "Sistemas .NET, TypeScript y Python",
                           "Desarrollo con agentes y Claude Code")):
        a = 7 * i / 3
        lado = "opacity:{};transform:translateY({}px)"
        pasos = [(a, lado.format(0, 14)), (a + .35, lado.format(1, 0)), (a + 2, lado.format(1, 0)), (a + 2.33, lado.format(0, -14))]
        c = L.anim(pasos, ease, f"opacity:{int(i == 0)};")
        L.texto(f, 58, 304, 21, MUTED, clase=c)
    L.css.append(".r1{animation-delay:.85s!important}")
    # huella: se dibuja una vez y luego un lector la recorre en bucle
    cx, cy, arriba, abajo = 716, 170, 34, 296
    L.css.append(f"@keyframes traza{{from{{stroke-dashoffset:1}}}}.h{{animation:traza 1.4s {ease} backwards}}")
    for pts in huella(cx, cy, 10, 11.8, random.Random(12)):
        d = curva(pts)
        y = sum(p[1] for p in pts) / len(pts)
        L.add(f'<path class="h" style="animation-delay:{.2 + (y - arriba) / 260:.2f}s" d="{d}" pathLength="1" '
              f'stroke-dasharray="1" fill="none" stroke="#6A67B5" stroke-width="5" stroke-linecap="round"/>')
        t = 2 + 2 * (y - arriba) / (abajo - arriba)
        c = L.anim([(t, "opacity:0"), (t + .2, "opacity:1"), (5.8, "opacity:1"), (6.5, "opacity:0")], "ease-out")
        L.add(f'<path class="{c}" d="{d}" fill="none" stroke="url(#arco)" stroke-width="5" stroke-linecap="round"/>')
    c = L.anim([(1.8, "opacity:0;transform:translateY(0)"), (2, "opacity:1;transform:translateY(0)"),
                (4, f"opacity:1;transform:translateY({abajo - arriba}px)"),
                (4.3, f"opacity:0;transform:translateY({abajo - arriba}px)")], "linear", "opacity:0;")
    L.add(f'<rect class="{c}" x="{cx - 132}" y="{arriba}" width="264" height="4" rx="2" fill="{FG}"/>')
    L.guardar("portada.svg")


def agentes():
    L = Lienzo(900, 330, "Flujo de trabajo: plan, agentes en paralelo, pruebas y producción", 10, luces=(CIAN, ROSA))
    tonos = (CIAN, VIOLETA, ROSA)
    ys = (62, 144, 226)
    ida = [f"M146 144C184 144 180 {y} 216 {y}" for y in ys]
    vuelta = [f"M422 {y}C460 {y} 454 144 492 144" for y in ys]
    fin = "M644 144L692 144"
    falla = "M568 176C568 300 460 298 330 298C190 298 82 298 82 178"
    for d in ida + vuelta + [fin]:
        L.cable(d)
    L.cable(falla, 'stroke-dasharray="4 8"')
    for i in range(3):
        L.pulso(ida[i], 1.1, 1.9, tonos[i])
        L.pulso(vuelta[i], 3 + .15 * i, 3.8 + .15 * i, tonos[i])
        L.pulso(ida[i], 6, 6.6, tonos[i])
        L.pulso(vuelta[i], 7.1 + .1 * i, 7.7 + .1 * i, tonos[i])
    L.pulso(falla, 4.6, 5.6, BAD, 8)
    L.pulso(fin, 8.3, 8.7, largo=40)
    L.nodo(82, 144, 128, 64, "Plan", "map", [(.2, 1.1, AMBAR), (5.5, 6, AMBAR)], tono=AMBAR)
    for i, (y, s, ico) in enumerate(zip(ys, ("Explorar", "Implementar", "Revisar"), ("search", "code-xml", "eye"))):
        L.nodo(319, y, 206, 64, s, ico, [(1.8 + .1 * i, 2.8 + .15 * i, tonos[i]), (6.5, 7 + .1 * i, tonos[i])], tono=tonos[i])
    L.nodo(568, 144, 152, 64, "Pruebas", "flask-conical", [(3.9, 4.6, BAD), (7.8, 8.3, MENTA)], tono=MENTA)
    c = L.anim([(8.75, "opacity:0;transform:translateY(0)"), (8.8, "opacity:1;transform:translateY(0)"),
                (9.7, "opacity:1;transform:translateY(-200px)"), (9.75, "opacity:0;transform:translateY(-200px)")],
               "cubic-bezier(.77,0,.175,1)", "opacity:0;")
    L.add(f'<g class="{c}"><g transform="rotate(-45 786 84)">{icono("rocket", 762, 60, 48, FG)}</g></g>')
    L.nodo(786, 144, 188, 64, "Producción", "rocket", [(8.6, 9.6, OK)], final=1)
    L.texto("si falla, vuelve al plan", 600, 250, 20, BAD)
    L.guardar("agentes.svg")


def terminal():
    L = Lienzo(900, 350, "Sesión ilustrativa de Claude Code", 12, luces=(CORAL, AMBAR))
    naranja = "#E88A6A"
    L.add(f'<rect x="28" y="26" width="844" height="298" rx="14" fill="#160D12" stroke="{LINE}" stroke-width="2"/>')
    for i, col in enumerate((BAD, "#F5D76E", OK)):
        L.add(f'<circle cx="{56 + 24 * i}" cy="52" r="7" fill="{col}"/>')
    L.texto("Claude Code", 450, 59, 20, MUTED, "middle", MONO)
    L.css.append("@keyframes brinca{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}"
                 ".b{animation:brinca .9s cubic-bezier(.77,0,.175,1) infinite}")
    L.add(f'<g class="b">{marca("claudecode", 744, 206, 100, naranja)}</g>')
    # el pedido se escribe letra por letra
    pedido, x, y = "agrega notas de crédito", 88, 112
    L.texto(">", 56, y, 24, OK, fuente=MONO)
    paso = MONO.ancho("a", 24)
    vis = [k for k, ch in enumerate(pedido) if ch != " "]
    for k, g in zip(vis, MONO.glifos(pedido, x, y, 24)):
        t = .4 + .07 * k
        c = L.anim([(t, "opacity:0"), (t + .01, "opacity:1"), (11.4, "opacity:1"), (11.7, "opacity:0")], "linear")
        L.add(f'<g class="{c}" fill="{FG}">{g}</g>')
    n = len(pedido)
    c = L.anim([(.4, "transform:translateX(0)")] + [(.4 + .07 * k, f"transform:translateX({paso * k:.1f}px)") for k in range(1, n + 1)]
               + [(11.7, f"transform:translateX({paso * n:.1f}px)"), (11.71, "transform:translateX(0)")], "steps(1,end)",
               f"transform:translateX({paso * n:.1f}px);")
    L.add(f'<rect class="{c}" x="{x + 2}" y="{y - 20}" width="12" height="26" fill="{OK}"/>')
    L.css.append("@keyframes gira{to{transform:rotate(360deg)}}.g{animation:gira .8s linear infinite;transform-box:fill-box;transform-origin:center}")
    pasos = [("Lee CLAUDE.md y el grafo de código", 2.4, 3.7), ("Reparte el trabajo a 3 subagentes", 4, 6), ("Revisa el cambio y corrige", 6.3, 8), ("Pruebas en verde", 8.3, 9.6)]
    for i, (s, t0, t1) in enumerate(pasos):
        yy = 166 + 42 * i
        c = L.visible([(t0, 11.4)])
        L.texto(s, 96, yy, 22, FG, fuente=MONO, clase=c)
        c = L.visible([(t0, t1)], .1, final=0)
        L.add(f'<g class="{c}"><circle class="g" cx="68" cy="{yy - 8}" r="9" fill="none" stroke="{naranja}" stroke-width="3" stroke-dasharray="36 21"/></g>')
        c = L.visible([(t1 + .1, 11.4)], .15)
        L.add(f'<path class="{c}" d="M59 {yy - 8}l7 7l12 -14" fill="none" stroke="{OK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    L.chispas(794, 240, 9.8, 60)
    L.guardar("claude-code.svg")


# etiqueta: (icono, color de fondo)
TECNO = {
    "Claude Code": ("claudecode", "#C15F3C"), ".NET": ("dotnet", "#512BD4"), "TypeScript": ("typescript", "#2F6FB5"),
    "React": ("react", "#087EA4"), "Node.js": ("nodedotjs", "#3F7F2F"), "Next.js": ("nextdotjs", "#111111"),
    "Astro": ("astro", "#9B2FCB"), "Tailwind": ("tailwindcss", "#0E7C9B"), "Expo": ("expo", "#33394A"),
    "Python": ("python", "#3572A5"), "PostgreSQL": ("postgresql", "#3F62D8"), "SQL Server": ("database", "#BE2A25"),
    "NestJS": ("nestjs", "#D01F42"), "Django": ("django", "#0F5B3E"), "GitHub Actions": ("githubactions", "#1F6FD6"),
    "Cloudflare": ("cloudflare", "#B8560B"), "Hono": ("hono", "#C44F00"), "MCP": ("modelcontextprotocol", "#111111"),
    "EF Core": ("layers", "#6D3FC4"), "XAdES-BES": ("pen-line", "#A8336F"), "IIS": ("server", "#0B6CAD"),
    "Clean Architecture": ("layers", "#0B7A6B"), "Playwright": ("drama", "#23803A"), "ZKTeco": ("fingerprint-pattern", "#0B7D57"),
    "Windows Server": ("server", "#0B6CAD"),
}


def etiquetas():
    """Una imagen por tecnología, para que en el móvil pasen de línea como texto."""
    (SALIDA / "tags").mkdir(exist_ok=True)
    for s, (n, col) in TECNO.items():
        w = round(46 + TXT.ancho(s, 17) + 14)
        dib = (marca if n in ICONOS["marcas"] else icono)(n, 14, 8, 20, "#fff")
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img"><title>{s}</title>'
               f'<rect x=".75" y=".75" width="{w - 1.5}" height="34.5" rx="10" fill="{col}" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>'
               f'{dib}<g fill="#fff">{"".join(TXT.glifos(s, 44, 24, 17))}</g></svg>')
        nombre = s.lower().replace(".", "").replace(" ", "-")
        (SALIDA / "tags" / f"{nombre}.svg").write_text(svg, encoding="utf-8")


def secciones():
    """Títulos de sección: franja con un degradado que se desplaza."""
    for nombre, s, ico, (a, b, c) in (("agentes", "Desarrollo con agentes", "bot", (AMBAR, CORAL, ROSA)),
                                      ("proyectos", "Proyectos", "rocket", (CIAN, MENTA, LIMA)),
                                      ("herramientas", "También uso", "wrench", (ROSA, VIOLETA, CIAN))):
        paradas = "".join(f'<stop offset="{i / 4}" stop-color="{x}"/>' for i, x in enumerate((a, b, c, b, a)))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="96" viewBox="0 0 900 96" role="img"><title>{s}</title>'
               f'<style>@keyframes d{{to{{transform:translateX(-1800px)}}}}.d{{animation:d 14s linear infinite}}'
               f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
               f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x2="1800" spreadMethod="repeat">{paradas}</linearGradient>'
               f'<clipPath id="m"><rect width="900" height="96" rx="20"/></clipPath></defs>'
               f'<g clip-path="url(#m)"><rect class="d" width="3600" height="96" fill="url(#g)"/></g>'
               f'<rect x="22" y="20" width="56" height="56" rx="16" fill="#1A1440"/>{icono(ico, 34, 32, 32, b)}'
               f'<g fill="#1A1440">{"".join(TIT.glifos(s, 98, 62, 40))}</g></svg>')
        (SALIDA / f"titulo-{nombre}.svg").write_text(svg, encoding="utf-8")


def resumen():
    """Cinco áreas de trabajo; cada una da un salto por turno."""
    L = Lienzo(900, 190, "Facturación, contabilidad, bodegas, producción y biometría", 7.5, luces=(AMBAR, CIAN))
    for i, (s, ico, col) in enumerate((("Facturación", "receipt-text", AMBAR), ("Contabilidad", "calculator", CORAL), ("Bodegas", "warehouse", CIAN),
                                       ("Producción", "factory", ROSA), ("Biometría", "fingerprint-pattern", MENTA))):
        x, t = 22 + 173 * i, .4 + 1.3 * i
        c = L.anim([(t, "transform:translateY(0)"), (t + .3, "transform:translateY(-12px)"), (t + .75, "transform:translateY(0)")],
                   "cubic-bezier(.45,0,.55,1)")
        L.add(f'<g class="{c}"><rect x="{x}" y="28" width="164" height="136" rx="18" fill="{col}"/>{icono(ico, x + 57, 46, 50, BG)}'
              f'<g fill="{BG}">{"".join(TXT.glifos(s, x + 82, 140, 24, "middle"))}</g></g>')
    L.guardar("resumen.svg")


def tecnologias():
    """Dos filas que se desplazan en sentidos opuestos."""
    filas = [["Claude Code", ".NET", "TypeScript", "React", "Node.js", "Next.js", "Astro", "Tailwind", "Expo"],
             ["Python", "PostgreSQL", "SQL Server", "NestJS", "Django", "GitHub Actions", "Cloudflare", "Hono", "MCP"]]
    L = Lienzo(900, 220, "Tecnologías que uso", 32, luces=(VIOLETA, CORAL))
    L.add(f'<defs><clipPath id="m"><rect width="900" height="220" rx="20"/></clipPath>'
          f'<linearGradient id="f"><stop stop-color="#000"/><stop offset=".09" stop-color="#fff"/><stop offset=".91" stop-color="#fff"/>'
          f'<stop offset="1" stop-color="#000"/></linearGradient><mask id="v"><rect width="900" height="220" fill="url(#f)"/></mask></defs>')
    for j, fila in enumerate(filas):
        y, x, g = 28 + 88 * j, 0, ""
        for s in fila:
            n, col = TECNO[s]
            w = 64 + 14 + TXT.ancho(s, 27) + 38
            g += f'<rect x="{x:.1f}" y="{y}" width="64" height="64" rx="16" fill="{col}" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'
            g += (marca if n in ICONOS["marcas"] else icono)(n, x + 13, y + 13, 38, "#fff")
            g += f'<g fill="{FG}">{"".join(TXT.glifos(s, x + 78, y + 42, 27))}</g>'
            x += w
        a, b = (0, -x) if j == 0 else (-x, 0)
        L.css.append(f"@keyframes m{j}{{from{{transform:translateX({a:.1f}px)}}to{{transform:translateX({b:.1f}px)}}}}.m{j}{{animation:m{j} 32s linear infinite}}")
        L.add(f'<g mask="url(#v)"><g class="m{j}"><g id="f{j}">{g}</g><use href="#f{j}" x="{x:.1f}"/></g></g>')
    L.guardar("tecnologias.svg")


def otros():
    """Cuatro tarjetas: DConta, Nexus, Nube y Orbe."""
    L = Lienzo(900, 480, "DConta, DIKA Nexus, DIKA Nube y Orbe", 8, ("puzzle", "Otros sistemas"), (VIOLETA, CIAN))
    suave = "cubic-bezier(.23,1,.32,1)"
    for x, y, s, ico, col, fondo in ((20, 20, "DConta", "scale", AMBAR, "#4A2F12"), (460, 20, "DIKA Nexus", "messages-square", ROSA, "#4B1840"),
                                     (20, 250, "DIKA Nube", "cloud-upload", CIAN, "#0F3A56"), (460, 250, "Orbe", "ticket", MENTA, "#0F4238")):
        L.add(f'<rect x="{x}" y="{y}" width="420" height="210" rx="16" fill="{fondo}" stroke="{col}" stroke-opacity=".6" stroke-width="2"/>{icono(ico, x + 22, y + 20, 34, col)}')
        L.texto(s, x + 68, y + 46, 26, FG, fuente=TIT)
    # DConta: la balanza oscila hasta que debe = haber
    c = L.anim([(.3, "transform:rotate(0)"), (1, "transform:rotate(-11deg)"), (2, "transform:rotate(8deg)"), (2.9, "transform:rotate(-4deg)"),
                (3.6, "transform:rotate(0)")], "cubic-bezier(.45,0,.55,1)", "transform-origin:230px 132px;")
    L.add(f'<path d="M230 132L214 172H246Z" fill="#9C6B34"/>')
    L.add(f'<g class="{c}"><rect x="70" y="126" width="320" height="10" rx="5" fill="{FG}"/>'
          f'<rect x="80" y="92" width="96" height="34" rx="7" fill="{AMBAR}"/><rect x="284" y="92" width="96" height="34" rx="7" fill="{CORAL}"/></g>')
    L.texto("Debe", 128, 208, 22, FG, "middle")
    L.texto("Haber", 332, 208, 22, FG, "middle")
    c = L.visible([(3.6, 7.5)])
    L.texto("=", 230, 212, 36, AMBAR, "middle", TIT, c)
    # Nexus: conversación
    for i, (x, w, y, col, izq) in enumerate(((484, 190, 92, "#8A3A78", 1), (640, 216, 134, ROSA, 0), (484, 140, 176, "#8A3A78", 1))):
        t = .5 + 1.5 * i
        c = L.anim([(t, "opacity:0;transform:translateY(14px) scale(.95)"), (t + .4, "opacity:1;transform:translateY(0) scale(1)"),
                    (7.4, "opacity:1;transform:translateY(0) scale(1)"), (7.7, "opacity:0;transform:translateY(0) scale(1)")], suave,
                   f"transform-box:fill-box;transform-origin:{'left' if izq else 'right'} bottom;")
        L.add(f'<g class="{c}"><rect x="{x}" y="{y}" width="{w}" height="34" rx="15" fill="{col}"/>'
              f'<rect x="{x + 18}" y="{y + 13}" width="{w - 60}" height="8" rx="4" fill="{FG if izq else BG}" opacity=".75"/></g>')
    # Nube: la subida se corta y continúa desde donde iba
    L.add(f'<rect x="44" y="352" width="372" height="22" rx="11" fill="{BG}"/>')
    c = L.anim([(.4, "transform:scaleX(.03)"), (2, "transform:scaleX(.55)"), (3.8, "transform:scaleX(.55)"), (5.4, "transform:scaleX(1)"),
                (7.4, "transform:scaleX(1)"), (7.6, "transform:scaleX(.03)")], "linear", "transform-origin:44px 0;")
    L.add(f'<rect class="{c}" x="44" y="352" width="372" height="22" rx="11" fill="{CIAN}"/>')
    for s, a, b, col, fin in (("subiendo", .3, 1.9, MUTED, 0), ("en pausa", 2.2, 3.6, BAD, 0), ("reanudada", 3.9, 5.2, CIAN, 0), ("completa", 5.5, 7.3, CIAN, 1)):
        c = L.visible([(a, b)], .2, fin)
        L.texto(s, 230, 420, 22, col, "middle", clase=c)
    # Orbe: estados del ticket
    for i, (s, x) in enumerate((("Abierto", 532), ("En curso", 670), ("Resuelto", 808))):
        c = L.visible([(.5 + 1.9 * i, 2.2 + 1.9 * i if i < 2 else 7.4)], final=int(i == 2))
        caja = f'<rect x="{x - 62}" y="340" width="124" height="48" rx="24"'
        L.add(f'{caja} fill="{BG}" stroke="{LINE}" stroke-width="2"/>')
        L.texto(s, x, 371, 21, FG, "middle")
        L.add(f'<g class="{c}">{caja} fill="{(CORAL, AMBAR, MENTA)[i]}"/><g fill="{BG}">{"".join(TXT.glifos(s, x, 371, 21, "middle"))}</g></g>')
    L.chispas(808, 364, 4.4, 50)
    L.texto("historial inmutable", 670, 428, 20, MUTED, "middle")
    L.guardar("otros.svg")


def facturacion():
    L = Lienzo(900, 250, "Facturación: firma, cola, reintento ante un corte y autorización del SRI", 9, ("receipt-text", "Facturación electrónica como servicio"), (AMBAR, CORAL))
    y = 116
    tramos = ["M168 116L214 116", "M358 116L404 116", "M548 116L724 116"]
    for d in tramos:
        L.cable(d)
    L.pulso(tramos[0], .9, 1.3, largo=40)
    L.pulso(tramos[1], 2, 2.4, largo=40)
    L.pulso("M548 116L628 116", 3, 3.5, BAD, 30)
    L.pulso(tramos[2], 5.2, 5.9, largo=20)
    c = L.visible([(3.4, 4.9)], final=0)
    L.add(f'<path class="{c}" d="M626 106l20 20m0 -20l-20 20" stroke="{BAD}" stroke-width="5" stroke-linecap="round"/>')
    L.texto("sin respuesta", 636, 82, 20, BAD, "middle", clase=c)
    c = L.visible([(5.1, 6.6)], final=0)
    L.texto("reintento", 636, 82, 20, OK, "middle", clase=c)
    for x, s, ico, tr in ((96, "Factura", "file-text", (.2, 1, OK)), (286, "Firma", "pen-line", (1.3, 2.1, OK)),
                          (476, "Cola", "layers", (2.4, 5.3, OK)), (796, "SRI", "landmark", (5.9, 6.5, OK))):
        L.nodo(x, y, 144, 100, s, ico, [tr], arriba=True)
    L.chispas(780, 200, 6.6, 80)
    c = L.anim([(6.4, "opacity:0;transform:scale(1.25)"), (6.7, "opacity:1;transform:scale(1)"),
                (8.5, "opacity:1;transform:scale(1)"), (8.8, "opacity:0;transform:scale(1)")],
               "cubic-bezier(.23,1,.32,1)", "transform-box:fill-box;transform-origin:center;")
    L.add(f'<g transform="rotate(-7 772 202)"><g class="{c}"><rect x="672" y="178" width="200" height="46" rx="8" '
          f'fill="{BG}" stroke="{OK}" stroke-width="4"/><g fill="{OK}">'
          f'{"".join(TIT.glifos("AUTORIZADA", 772, 209, 22, "middle"))}</g></g></g>')
    L.guardar("facturacion.svg")


def abastecimiento():
    L = Lienzo(900, 240, "Abastecimiento: pedido, supervisor, gerencia, despacho, guía y recepción", 10, ("truck", "Abastecimiento de bodegas por región"), (CIAN, VIOLETA))
    xs = [85, 231, 377, 523, 669, 815]
    pasos = [("Pedido", "clipboard-list"), ("Supervisor", "user-check"), ("Gerencia", "briefcase"), ("Despacho", "package-check"),
             ("Guía", "file-check"), ("Recepción", "warehouse")]
    y = 136
    L.cable(f"M{xs[0]} {y}L{xs[-1]} {y}")
    llega = [.4 + 1.5 * i for i in range(6)]
    mov = [(0, "opacity:0;transform:translateX(0)"), (.3, "opacity:1;transform:translateX(0)")]
    for i in range(1, 6):
        mov += [(llega[i] - .8, f"opacity:1;transform:translateX({xs[i - 1] - xs[0]}px)"),
                (llega[i], f"opacity:1;transform:translateX({xs[i] - xs[0]}px)")]
    d = xs[5] - xs[0]
    mov += [(9.4, f"opacity:1;transform:translateX({d}px)"), (9.7, f"opacity:0;transform:translateX({d}px)")]
    for x, (s, ico), t in zip(xs, pasos, llega):
        L.add(f'<circle cx="{x}" cy="{y}" r="30" fill="{PANEL}" stroke="{LINE}" stroke-width="3"/>{icono(ico, x - 15, y - 15, 30, OK)}')
        c = L.visible([(t, 9.4)])
        L.add(f'<g class="{c}"><circle cx="{x}" cy="{y}" r="31" fill="{OK}"/>{icono(ico, x - 15, y - 15, 30, BG)}</g>')
        L.texto(s, x, 202, 22, FG, "middle")
    c = L.anim(mov, base=f"transform:translateX({d}px);")
    L.add(f'<g class="{c}">{icono("truck", xs[0] - 27, 38, 54, FG)}</g>')
    L.chispas(xs[5], y, llega[5], 54)
    L.guardar("abastecimiento.svg")


def costeo():
    L = Lienzo(900, 260, "Costeo: el costo de un lote se reparte entre los cortes según su valor", 8, ("factory", "Producción y costeo de lotes"), (ROSA, AMBAR))
    base, w, x0 = 196, 116, 268
    cortes = [("Lomo", 142), ("Pulpa", 104), ("Costilla", 78), ("Molida", 52), ("Hueso", 18)]
    L.add(f'<rect x="48" y="54" width="150" height="142" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
    # el lote se vacía mientras crecen los cortes
    c = L.anim([(.6, "transform:scaleY(1)"), (4, "transform:scaleY(.06)"), (7.2, "transform:scaleY(.06)"),
                (7.8, "transform:scaleY(1)")], base="transform-box:fill-box;transform-origin:bottom;transform:scaleY(.06);")
    L.add(f'<rect class="{c}" x="48" y="54" width="150" height="142" rx="10" fill="{FG}"/>')
    L.texto("Costo del lote", 123, 232, 22, MUTED, "middle")
    L.cable(f"M{x0 - 24} {base}L872 {base}")
    for i, (s, h) in enumerate(cortes):
        x = x0 + i * (w + 6)
        a = .8 + .45 * i
        c = L.anim([(a, "transform:scaleY(.02)"), (a + 1.5, "transform:scaleY(1)"), (7.1, "transform:scaleY(1)"),
                    (7.7, "transform:scaleY(.02)")], base="transform-box:fill-box;transform-origin:bottom;")
        L.add(f'<rect class="{c}" x="{x + 8}" y="{base - h}" width="{w - 16}" height="{h}" rx="6" fill="{(ROSA, CORAL, AMBAR, MENTA, CIAN)[i]}"/>')
        L.texto(s, x + w / 2, 232, 22, FG, "middle")
    L.guardar("costeo.svg")


def biometria():
    L = Lienzo(900, 256, "Biometría: sin internet los registros esperan en la PC y se envían al volver", 10, ("utensils", "Control de comedores con huella"), (MENTA, CIAN))
    y = 116
    izq, der = "M184 116L356 116", "M544 116L716 116"
    L.cable(izq)
    L.cable(der)
    L.nodo(106, y, 156, 100, "Huella", "fingerprint-pattern", [(.1, .4, OK), (2.5, 2.7, OK), (4, 4.3, OK)], arriba=True)
    L.nodo(450, y, 188, 100, "Agente en PC", "monitor", arriba=True)
    L.nodo(794, y, 156, 100, "Web", "globe", [(1.7, 2.3, OK), (7.6, 9.2, OK)], final=1, arriba=True)
    L.pulso(izq, .3, .9, largo=20)
    L.pulso(der, 1, 1.7, largo=20)
    # corte de red
    c = L.visible([(2.4, 6)], final=0)
    L.add(f'<g class="{c}"><path d="M600 116h60" stroke="{BG}" stroke-width="9"/>'
          f'<path d="M620 106l20 20m0 -20l-20 20" stroke="{BAD}" stroke-width="5" stroke-linecap="round"/></g>')
    L.texto("sin internet", 630, 80, 20, BAD, "middle", clase=c)
    for i in range(4):
        t = 2.6 + .75 * i
        L.pulso(izq, t, t + .6, largo=20)
        c = L.visible([(t + .6, 6.4 + .3 * i)], .15, final=0)
        L.add(f'<rect class="{c}" x="{378 + 38 * i}" y="182" width="30" height="16" rx="4" fill="{OK}"/>')
        L.pulso(der, 6.4 + .3 * i, 7.1 + .3 * i, largo=12)
    c = L.visible([(3.2, 6.4)], final=0)
    L.texto("en espera", 450, 230, 20, MUTED, "middle", clase=c)
    L.guardar("biometria.svg")


if __name__ == "__main__":
    TIT, TXT = Letra(sys.argv[1], wght=780, wdth=118), Letra(sys.argv[1], wght=560, wdth=100)
    MONO = Letra(sys.argv[2], wght=500)
    noche = tema("#1A1440", "#2A2160", "#5A4DA0", LIMA)
    for f, t in ((portada, noche), (agentes, noche), (tecnologias, noche), (resumen, noche), (otros, noche),
                 (terminal, tema("#2E1620", "#44222E", "#8A4B52", LIMA, "#E6C3BC")),
                 (facturacion, tema("#33170F", "#4E2718", "#95593A", AMBAR, "#EBCDB8")),
                 (abastecimiento, tema("#0B2440", "#143A5E", "#35719C", CIAN, "#B9DAEE")),
                 (costeo, tema("#34103A", "#4E1D56", "#8E4C98", ROSA, "#E8C3EA")),
                 (biometria, tema("#0A2E2C", "#124844", "#2F8076", MENTA, "#B5E3D6"))):
        globals().update(t)
        f()
    etiquetas()
    secciones()
