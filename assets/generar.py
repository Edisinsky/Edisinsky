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


CLARO = "#DAD7EF"
SALIDA = Path(__file__).parent
ICONOS = json.loads((SALIDA / "iconos.json").read_text(encoding="utf-8"))


def icono(nombre, x, y, t, color):
    """Icono de Lucide de lado t, con la esquina superior izquierda en x,y."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({t / 24:.3f})" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONOS["lucide"][nombre]}</g>')


def marca(nombre, x, y, t, color):
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({t / 24:.3f})" fill="{color}" d="{ICONOS["marcas"][nombre]}"/>'


def peso_id(ejes):
    return "g" + "".join(str(v) for v in ejes.values())


class Letra:
    def __init__(self, ruta, **ejes):
        self.f = instantiateVariableFont(TTFont(ruta), ejes)
        self.gs, self.cmap = self.f.getGlyphSet(), self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.id = f"{peso_id(ejes)}"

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


def marco(w, h, titulo, css, cuerpo, luces):
    """Documento SVG con fondo del tema y dos luces de color en las esquinas."""
    css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    grad = "".join(f'<radialGradient id="luz{i}"><stop stop-color="{c}" stop-opacity=".34"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   for i, c in enumerate(luces))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h:.0f}" viewBox="0 0 {w} {h:.0f}" role="img">'
            f'<title>{titulo}</title><style>{css}</style><defs><clipPath id="borde"><rect width="{w}" height="{h:.0f}" rx="20"/></clipPath>{grad}</defs>'
            f'<g clip-path="url(#borde)"><rect width="{w}" height="{h:.0f}" fill="{BG}"/>'
            f'<ellipse cx="{w}" cy="0" rx="{w * .48:.0f}" ry="{min(h * .9, 330):.0f}" fill="url(#luz0)"/>'
            f'<ellipse cx="0" cy="{h:.0f}" rx="{w * .48:.0f}" ry="{min(h * .9, 330):.0f}" fill="url(#luz1)"/></g>{cuerpo}</svg>')


class Parrafos:
    """Compone texto con ajuste de línea. Cada glifo se define una vez y se reutiliza."""

    def __init__(self):
        self.defs, self.out = {}, []

    def poner(self, fuente, texto, x, y, t, w, alto, color, fuerte=None):
        """Escribe `texto` desde la línea base y; lo que va entre ** usa el color `fuerte`. Devuelve la y siguiente."""
        k, esp = t / fuente.upm, fuente.ancho(" ", t)
        palabras = [(p, i % 2) for i, tramo in enumerate(texto.split("**")) for p in tramo.replace(" ", " \0").split("\0") if p]
        # une fragmentos pegados ("**lote**,") para no cortarlos entre líneas
        grupos, act = [], []
        for p, f in palabras:
            act.append((p.rstrip(" "), f))
            if p.endswith(" "):
                grupos.append(act)
                act = []
        grupos.append(act)
        cx = x
        for g in grupos:
            an = sum(fuente.ancho(p, t) for p, _ in g)
            if cx > x and cx + an > x + w:
                cx, y = x, y + alto
            for p, f in g:
                usos, u = "", 0
                for ch in p:
                    n = fuente.cmap[ord(ch)]
                    gid = f"{fuente.id}{ord(ch)}"
                    if gid not in self.defs:
                        pen = SVGPathPen(fuente.gs, ntos=lambda v: f"{v:.0f}")
                        fuente.gs[n].draw(pen)
                        self.defs[gid] = pen.getCommands()
                    usos += f'<use href="#{gid}" x="{u:.0f}"/>'
                    u += fuente.gs[n].width
                self.out.append(f'<g transform="translate({cx:.1f} {y:.1f}) scale({k:.4f} {-k:.4f})" fill="{(fuerte or OK) if f else color}">{usos}</g>')
                cx += u * k
            cx += esp
        return y + alto

    def svg(self):
        return "<defs>" + "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.defs.items()) + "</defs>" + "".join(self.out)


def dibujo_etiqueta(s, x, y, k=1, col=None):
    """Etiqueta en dos piezas: icono sobre el acento de la tarjeta y nombre sobre fondo oscuro. Devuelve (svg, ancho)."""
    n, col = TECNO[s], col or OK
    s = VISIBLE.get(s, s)
    w = round(48 + TXT.ancho(s, 17) + 14)
    ti = 28 if n == "dotnet" else 20
    dib = (marca if n in ICONOS["marcas"] else icono)(n, 19 - ti / 2, 18 - ti / 2, ti, BG)
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k})"><rect x="1" y="1" width="{w - 2}" height="34" rx="10" fill="{PANEL}"/>'
            f'<path d="M38 1H11A10 10 0 0 0 1 11V25A10 10 0 0 0 11 35H38Z" fill="{col}"/>'
            f'<rect x="1" y="1" width="{w - 2}" height="34" rx="10" fill="none" stroke="{col}" stroke-width="1.5"/>{dib}'
            f'<g fill="{FG}">{"".join(TXT.glifos(s, 48, 24, 17))}</g></g>'), w * k


def fila_etiquetas(nombres, x, y, w, k=1, col=None):
    """Etiquetas con ajuste de línea. Devuelve (svg, y siguiente)."""
    out, cx = "", x
    for s in nombres:
        g, an = dibujo_etiqueta(s, cx, y, k, col)
        if cx > x and cx + an > x + w:
            cx, y = x, y + 43 * k
            g, an = dibujo_etiqueta(s, cx, y, k, col)
        out += g
        cx += an + 8 * k
    return out, y + 43 * k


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

    def guardar(self, nombre, titular=None, parrafo=None, etiquetas=(), quien=None, aporta=None):
        """Con titular genera dos archivos: escritorio y móvil (-m), con el texto bajo la animación."""
        css, cuerpo, h = "".join(self.css), "".join(self.el), self.h
        if self.cab:
            ico, s = self.cab
            h += 72
            cuerpo = (f'<rect x="24" y="22" width="52" height="52" rx="14" fill="{OK}"/>{icono(ico, 35, 33, 30, BG)}'
                      f'<g fill="{FG}">{"".join(TIT.glifos(s, 94, 58, 28))}</g><g transform="translate(0 72)">{cuerpo}</g>')
        if not titular:
            self.escribir(nombre, marco(self.w, h, self.titulo, css, cuerpo, self.luces))
            return
        for suf, w, k, m, tt, tp, ke in (("", 900, 1, 36, 30, 22, 1), ("-m", 450, .5, 22, 25, 19.5, .95)):
            if suf and self.cab:  # en móvil el título se compone a su propio tamaño
                g = Parrafos()
                y = g.poner(TIT, s, 76, 42, 21, w - 96, 26, FG)
                arriba = max(y - 10, 66)
                dib = (f'<rect x="20" y="18" width="44" height="44" rx="12" fill="{OK}"/>{icono(ico, 29, 27, 26, BG)}{g.svg()}'
                       f'<g transform="translate(0 {arriba - 36}) scale(.5)">{cuerpo[cuerpo.index('<g transform="translate(0 72)">'):]}</g>')
                y0 = arriba + self.h * k
            else:
                dib, y0 = f'<g transform="scale({k})">{cuerpo}</g>', h * k
            g = Parrafos()
            dib += f'<rect x="{m}" y="{y0 + 6:.0f}" width="{w - 2 * m}" height="1.5" fill="{LINE}"/>'
            y = g.poner(TIT, titular, m, y0 + 20 + tt, tt, w - 2 * m, tt * 1.22, FG)
            y = g.poner(TXT, parrafo, m, y + 6, tp, w - 2 * m, tp * 1.5, CLARO, FG)
            # dos recuadros: a quién sirve y qué aporta
            y -= tp * .55
            tb, an = tp - 2, (w - 2 * m - 16) / 2 if not suf else w - 2 * m
            cajas, fin = [], y
            for i, (rot, dibujo, txt) in enumerate((("A quién sirve", "users", quien), ("Qué aporta", "trending-up", aporta))):
                x, y1 = (m + i * (an + 16), y) if not suf else (m, fin + 12 * i)
                g.poner(TIT, rot, x + 54, y1 + 33, 18, an, 0, OK)
                f = g.poner(TXT, txt, x + 18, y1 + 66, tb, an - 32, tb * 1.42, CLARO, FG) - tb * 1.42 + 18
                cajas.append((x, y1, dibujo))
                fin = max(fin, f)
                if suf:
                    dib += self.caja(x, y1, an, f - y1, dibujo)
            if not suf:
                dib += "".join(self.caja(x, y1, an, fin - y1, d) for x, y1, d in cajas)
            e, y = fila_etiquetas(etiquetas, m, fin + 18, w - 2 * m, ke)
            self.escribir(nombre.replace(".svg", f"{suf}.svg"), marco(w, y + 14, self.titulo, css, dib + g.svg() + e, self.luces))

    @staticmethod
    def caja(x, y, w, h, ico):
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>'
                f'{icono(ico, x + 18, y + 14, 24, OK)}')

    @staticmethod
    def escribir(nombre, svg):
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


def orbita(L, cx, cy, k):
    """Icono compuesto: un núcleo con las iniciales y los sistemas girando alrededor."""
    anillos = ((84 * k, 26, (("receipt-text", AMBAR), ("fingerprint-pattern", MENTA), ("truck", CIAN))),
               (146 * k, -44, (("factory", ROSA), ("calculator", CORAL), ("messages-square", VIOLETA), ("cloud-upload", CIAN), ("ticket", LIMA))))
    L.css.append("@keyframes giro{to{transform:rotate(360deg)}}@keyframes flujo{to{stroke-dashoffset:-24}}.fl{animation:flujo 1.2s linear infinite}")
    for j, (radio, dur, sistemas) in enumerate(anillos):
        sentido, t = "normal" if dur > 0 else "reverse", (50 - 2 * j) * k
        contra = "reverse" if dur > 0 else "normal"
        L.css.append(f".o{j}{{animation:giro {abs(dur)}s linear infinite {sentido};transform-origin:{cx}px {cy}px}}"
                     f".c{j}{{animation:giro {abs(dur)}s linear infinite {contra};transform-box:fill-box;transform-origin:center}}")
        L.add(f'<circle cx="{cx}" cy="{cy}" r="{radio:.1f}" fill="none" stroke="{LINE}" stroke-width="2" stroke-dasharray="3 9" stroke-linecap="round"/>')
        g = ""
        for i, (ico, col) in enumerate(sistemas):
            a = 2 * math.pi * i / len(sistemas) - math.pi / 2 + .5 * j
            x, y = cx + radio * math.cos(a), cy + radio * math.sin(a)
            g += f'<path class="fl" d="M{x:.1f} {y:.1f}L{cx} {cy}" stroke="{col}" stroke-opacity=".55" stroke-width="2.5" stroke-dasharray="4 8"/>'
        for i, (ico, col) in enumerate(sistemas):
            a = 2 * math.pi * i / len(sistemas) - math.pi / 2 + .5 * j
            x, y = cx + radio * math.cos(a), cy + radio * math.sin(a)
            g += (f'<g class="c{j}"><rect x="{x - t / 2:.1f}" y="{y - t / 2:.1f}" width="{t:.1f}" height="{t:.1f}" rx="{t * .3:.1f}" fill="{col}" stroke="{BG}" stroke-width="4"/>'
                  f'{icono(ico, x - t * .29, y - t * .29, t * .58, BG)}</g>')
        L.add(f'<g class="o{j}">{g}</g>')
    n = 74 * k
    L.css.append("@keyframes late{50%{transform:scale(1.35);opacity:0}}.la{animation:late 3s cubic-bezier(.23,1,.32,1) infinite;transform-box:fill-box;transform-origin:center}")
    r = f'x="{cx - n / 2:.1f}" y="{cy - n / 2:.1f}" width="{n:.1f}" height="{n:.1f}" rx="{n * .3:.1f}"'
    L.add(f'<defs><linearGradient id="nucleo" x2="1" y2="1"><stop stop-color="{AMBAR}"/><stop offset=".5" stop-color="{ROSA}"/><stop offset="1" stop-color="{VIOLETA}"/></linearGradient></defs>'
          f'<rect class="la" {r} fill="none" stroke="{ROSA}" stroke-width="3" opacity=".7"/><rect {r} fill="url(#nucleo)" stroke="{BG}" stroke-width="5"/>'
          f'<g fill="{BG}">{"".join(TIT.glifos("EC", cx, cy + n * .14, n * .4, "middle"))}</g>')


def portada():
    nombres = ("receipt-text", "truck", "database", "warehouse", "code-xml", "messages-square")
    ease = "cubic-bezier(.23,1,.32,1)"
    for suf, w, h, cx, cy in (("", 900, 400, 694, 200), ("-m", 450, 600, 225, 408)):
        mov = bool(suf)
        L = Lienzo(w, h, "Eddy Castro, Software Engineer", 9, luces=(ROSA, CIAN))
        # fondo: los iconos de los sistemas suben en diagonal sin fin
        paso, filas, cols = 100, h // 100 + 3, w // 100 + 3
        L.css.append(f"@keyframes deriva{{to{{transform:translate(-{paso * 3}px,-{paso * 2}px)}}}}.d{{animation:deriva 48s linear infinite}}")
        iconos = "".join(f'<use href="#i{(c % 3) + 3 * (f % 2)}" x="{c * paso + (f % 2) * 50}" y="{f * paso}"/>'
                         for f in range(filas + 2) for c in range(-1, cols + 3))
        defs = "".join(f'<g id="i{i}">{icono(n, 0, 0, 34, COLORES[i])}</g>' for i, n in enumerate(nombres))
        eje, ini, fin = ('x2="0" y2="1"', .36, .5) if mov else ("", .46, .62)
        L.add(f'<defs>{defs}<linearGradient id="v" {eje}><stop offset="{ini}" stop-color="#000"/><stop offset="{fin}" stop-color="#fff"/></linearGradient>'
              f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><rect width="{w}" height="{h}" rx="20" fill="url(#v)"/></mask></defs>'
              f'<g mask="url(#m)" opacity=".26"><g class="d">{iconos}</g></g>')
        orbita(L, cx, cy, 1.05 if mov else 1.08)
        m, t = (26, 60) if mov else (52, 92)
        L.css.append(f"@keyframes sube{{from{{opacity:0;transform:translateY(46px)}}}}.s{{animation:sube .9s {ease} backwards}}")
        y1 = 76 if mov else 146
        lineas = TIT.glifos("Eddy", m, y1, t) + TIT.glifos("Castro", m, y1 + t * .96, t)
        for i, g in enumerate(lineas):
            L.add(f'<g class="s" fill="{FG}" style="animation-delay:{.1 + i * .05:.2f}s">{g}</g>')
        y = y1 + t * .96
        L.texto("Software Engineer", m + 2, y + (38 if mov else 52), 24 if mov else 34, AMBAR, clase="s r1")
        L.css.append(".r1{animation-delay:.7s!important}")
        for i, f in enumerate(("Del requerimiento a producción", "Software que la gente usa cada día", "Desarrollo con agentes y Claude Code")):
            a, lado = 3 * i, "opacity:{};transform:translateY({}px)"
            c = L.anim([(a, lado.format(0, 14)), (a + .35, lado.format(1, 0)), (a + 2.6, lado.format(1, 0)), (a + 2.95, lado.format(0, -14))],
                       ease, f"opacity:{int(i == 0)};")
            L.texto(f, m + 2, y + (66 if mov else 90), 18 if mov else 22, CLARO, clase=c)
        L.guardar(f"portada{suf}.svg")


def impacto():
    """Tres cifras comprobadas en la documentación y el código de los sistemas."""
    datos = (("+10.000", "personas en el padrón de los comedores", "users", MENTA), ("9", "comedores que registran con huella", "utensils", AMBAR),
             ("6", "sistemas conectados al mismo facturador", "receipt-text", ROSA))
    for suf, w, tw, th in (("", 900, 276, 172), ("-m", 450, 418, 96)):
        L, g = Lienzo(w, 0, "Alcance de los sistemas", 6, luces=(MENTA, VIOLETA)), Parrafos()
        for i, (n, s, ico, col) in enumerate(datos):
            mov = bool(suf)
            x, y = (16, 16 + (th + 12) * i) if mov else (16 + (tw + 20) * i, 16)
            c = L.anim([(.3 + 1.6 * i, "transform:scale(1)"), (.6 + 1.6 * i, "transform:scale(1.07)"), (1.1 + 1.6 * i, "transform:scale(1)")],
                       "cubic-bezier(.45,0,.55,1)", "transform-box:fill-box;transform-origin:left;")
            L.add(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="18" fill="{PANEL}" stroke="{col}" stroke-opacity=".65" stroke-width="2"/>')
            if mov:
                L.add(icono(ico, x + tw - 44, y + 14, 26, col))
                L.add(f'<g class="{c}" fill="{col}">{"".join(TIT.glifos(n, x + 20, y + 48, 38))}</g>')
                g.poner(TXT, s, x + 20, y + 78, 18, tw, 0, CLARO)
            else:
                L.add(icono(ico, x + tw - 54, y + 22, 32, col))
                L.add(f'<g class="{c}" fill="{col}">{"".join(TIT.glifos(n, x + 22, y + 72, 40))}</g>')
                g.poner(TXT, s, x + 22, y + 112, 20, tw - 40, 27, CLARO)
        L.add(g.svg())
        L.h = 32 + (th if not suf else 3 * th + 24)
        L.guardar(f"impacto{suf}.svg")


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


# tecnología: icono
TECNO = {
    "Claude Code": "claudecode",
    ".NET": "dotnet",
    "TypeScript": "typescript",
    "React": "react",
    "Node.js": "nodedotjs",
    "Next.js": "nextdotjs",
    "Astro": "astro",
    "Tailwind": "tailwindcss",
    "Expo": "expo",
    "Python": "python",
    "PostgreSQL": "postgresql",
    "SQL Server": "database",
    "NestJS": "nestjs",
    "Django": "django",
    "GitHub Actions": "githubactions",
    "Cloudflare": "cloudflare",
    "Hono": "hono",
    "MCP": "modelcontextprotocol",
    "EF Core": "layers",
    "XAdES-BES": "pen-line",
    "IIS": "server",
    "Clean Architecture": "layers",
    "Playwright": "drama",
    "ZKTeco": "fingerprint-pattern",
    "Windows Server": "server",
}
VISIBLE = {".NET": "C#"}  # el icono ya dice .NET


def etiquetas():
    """Etiquetas sueltas de la última sección, para que en el móvil pasen de línea."""
    (SALIDA / "tags").mkdir(exist_ok=True)
    for s, col in zip(("Next.js", "Astro", "Tailwind", "Cloudflare", "Windows Server"), (AMBAR, CORAL, ROSA, VIOLETA, CIAN)):
        g, w = dibujo_etiqueta(s, 0, 0, col=col)
        (SALIDA / "tags" / f'{s.lower().replace(".", "").replace(" ", "-")}.svg').write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img"><title>{s}</title>{g}</svg>', encoding="utf-8")


def secciones():
    """Títulos de sección: franja con un degradado que se desplaza."""
    for nombre, s, sub, ico, (a, b, c) in (
            ("agentes", "Desarrollo con agentes", "Yo defino el rumbo, los agentes ejecutan", "bot", (AMBAR, CORAL, ROSA)),
            ("proyectos", "Proyectos", "Sistemas privados, hechos en equipo", "rocket", (CIAN, MENTA, LIMA)),
            ("herramientas", "También uso", "", "wrench", (ROSA, VIOLETA, CIAN))):
        paradas = "".join(f'<stop offset="{i / 4}" stop-color="{x}"/>' for i, x in enumerate((a, b, c, b, a)))
        for suf, w, h, li, ti, ts in (("", 900, 124 if sub else 96, 64, 40, 22), ("-m", 450, 88 if sub else 72, 46, 24, 16.5)):
            g = Parrafos()
            x = li + 44 if suf == "" else li + 32
            y = g.poner(TIT, s, x, h / 2 + (ti * .02 if sub else ti * .35), ti, w - x, ti, "#1A1440")
            if sub:
                g.poner(TXT, sub, x, y - ti + ts * 1.55, ts, w - x - 14, ts * 1.2, "#1A1440")
            svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{s}</title>'
                   f'<style>@keyframes d{{to{{transform:translateX(-1800px)}}}}.d{{animation:d 14s linear infinite}}'
                   f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
                   f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x2="1800" spreadMethod="repeat">{paradas}</linearGradient>'
                   f'<clipPath id="m"><rect width="{w}" height="{h}" rx="20"/></clipPath></defs>'
                   f'<g clip-path="url(#m)"><rect class="d" width="3600" height="{h}" fill="url(#g)"/></g>'
                   f'<rect x="20" y="{(h - li) / 2}" width="{li}" height="{li}" rx="{li * .28:.0f}" fill="#1A1440"/>{icono(ico, 20 + li * .22, h / 2 - li * .28, li * .56, b)}'
                   f'{g.svg()}</svg>')
            (SALIDA / f"titulo-{nombre}{suf}.svg").write_text(svg, encoding="utf-8")


def presentacion():
    for suf, w in (("", 900), ("-m", 450)):
        mov = bool(suf)
        L, g = Lienzo(w, 0, "Presentación de Eddy Castro", 7.5, luces=(ROSA, CIAN)), Parrafos()
        m = 22 if mov else 40
        t = 33 if mov else 52
        y = g.poner(TXT, "Hola, soy Eddy", m, 48 if mov else 62, 20 if mov else 24, w, 0, AMBAR)
        y = g.poner(TIT, "Convierto procesos de negocio en **software**", m, y + t * 1.3, t, w - 2 * m, t * 1.14, FG, ROSA)
        y = g.poner(TIT, "que llega a **producción**.", m, y, t, w - 2 * m, t * 1.14, FG, CIAN)
        tp = 19.5 if mov else 24
        y = g.poner(TXT, "**Software Engineer** en Ecuador, con formación en la **Escuela Politécnica Nacional**. Me encargo de todo el recorrido:",
                    m, y - (4 if mov else 10), tp, w - 2 * m, tp * 1.45, CLARO, AMBAR)
        # recorrido: la luz avanza de un paso al siguiente
        pasos = (("Requisito", "clipboard-list", AMBAR), ("Dominio", "boxes", CORAL), ("Código", "code-xml", ROSA),
                 ("Pruebas", "flask-conical", CIAN), ("Despliegue", "rocket", MENTA))
        an, d, cy = (w - 2 * m) / 5, 52 if mov else 76, y + (24 if mov else 38)
        x0 = m + an / 2
        L.cable(f"M{x0:.0f} {cy:.0f}L{x0 + 4 * an:.0f} {cy:.0f}")
        for i, (s, ico, col) in enumerate(pasos):
            x, a = x0 + an * i, .3 + 1.25 * i
            if i < 4:
                L.pulso(f"M{x + d / 2:.0f} {cy:.0f}L{x + an - d / 2:.0f} {cy:.0f}", a + .75, a + 1.2, pasos[i + 1][2], 40)
            r = f'x="{x - d / 2:.1f}" y="{cy - d / 2:.1f}" width="{d}" height="{d}" rx="{d * .28:.0f}"'
            ti = d * .5
            L.add(f'<rect {r} fill="{PANEL}" stroke="{col}" stroke-width="2.5"/>{icono(ico, x - ti / 2, cy - ti / 2, ti, col)}')
            c = L.visible([(a, 7)], .3)
            L.add(f'<g class="{c}"><rect {r} fill="{col}"/>{icono(ico, x - ti / 2, cy - ti / 2, ti, BG)}</g>')
            L.texto(s, x, cy + d / 2 + (24 if mov else 32), 15 if mov else 22, FG, "middle")
        L.add(g.svg())
        L.h = round(cy + d / 2 + (44 if mov else 58))
        L.guardar(f"presentacion{suf}.svg")


def areas():
    """Seis áreas, cada una con una miniatura en movimiento de 96 x 96."""
    rnd = random.Random(12)
    cresta = "".join(f'<path d="{curva(t)}"/>' for t in huella(131, 136, 5, 23.4, rnd))

    def factura(L, c):
        a = L.visible([(1.2, 5.6)])
        lineas = "".join(f'<rect class="{L.anim([(.3 + .25 * i, "transform:scaleX(.05)"), (.8 + .25 * i, "transform:scaleX(1)"), (5.6, "transform:scaleX(1)"), (5.9, "transform:scaleX(.05)")], base="transform-box:fill-box;transform-origin:left;")}" '
                         f'x="26" y="{22 + 14 * i}" width="{44 - 9 * i}" height="6" rx="3" fill="{c}"/>' for i in range(3))
        return (f'<rect x="14" y="6" width="68" height="84" rx="9" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width="3"/>{lineas}'
                f'<g class="{a}"><circle cx="70" cy="74" r="19" fill="{c}"/><path d="M61 74l7 7l12 -14" fill="none" stroke="{BG}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')

    def balance(L, c):
        a = L.anim([(.3, "transform:rotate(0)"), (1.2, "transform:rotate(-14deg)"), (2.3, "transform:rotate(9deg)"), (3.2, "transform:rotate(0)")],
                   "cubic-bezier(.45,0,.55,1)", "transform-origin:48px 52px;")
        return (f'<path d="M48 52L34 86H62Z" fill="{c}" fill-opacity=".4"/><g class="{a}"><rect x="2" y="48" width="92" height="7" rx="3.5" fill="{FG}"/>'
                f'<rect x="6" y="20" width="30" height="28" rx="6" fill="{c}"/><rect x="60" y="20" width="30" height="28" rx="6" fill="{c}" fill-opacity=".65"/></g>')

    def cajas(L, c):
        o = f'<rect x="2" y="86" width="92" height="5" rx="2.5" fill="{c}" fill-opacity=".45"/>'
        for i, (x, y) in enumerate(((10, 52), (52, 52), (31, 16))):
            a = L.anim([(.3 + .8 * i, "opacity:0;transform:translateY(-22px)"), (.8 + .8 * i, "opacity:1;transform:translateY(0)"),
                        (5.6, "opacity:1;transform:translateY(0)"), (5.9, "opacity:0;transform:translateY(0)")], "cubic-bezier(.23,1,.32,1)")
            o += f'<g class="{a}"><rect x="{x}" y="{y}" width="36" height="32" rx="6" fill="{c}"/><path d="M{x + 18} {y}v11" stroke="{BG}" stroke-width="5"/></g>'
        return o

    def barras(L, c):
        o = f'<rect x="2" y="86" width="92" height="5" rx="2.5" fill="{c}" fill-opacity=".45"/>'
        for i, h in enumerate((34, 72, 52, 24)):
            a = L.anim([(.3, "transform:scaleY(.3)"), (1.4 + .2 * i, "transform:scaleY(1)"), (3 + .2 * i, "transform:scaleY(.55)"),
                        (4.4, "transform:scaleY(1)"), (6, "transform:scaleY(.3)")], base="transform-box:fill-box;transform-origin:bottom;")
            o += f'<rect class="{a}" x="{6 + 22 * i}" y="{84 - h}" width="17" height="{h}" rx="5" fill="{c}" fill-opacity="{1 - .15 * i:.2f}"/>'
        return o

    def dedo(L, c):
        a = L.anim([(0, "transform:translateY(0)"), (2.8, "transform:translateY(84px)"), (5.6, "transform:translateY(0)")], "cubic-bezier(.45,0,.55,1)")
        return (f'<g transform="scale(.366)" fill="none" stroke="{c}" stroke-width="13" stroke-linecap="round">{cresta}</g>'
                f'<rect class="{a}" x="0" y="4" width="96" height="4" rx="2" fill="{FG}"/>')

    def codigo(L, c):
        L.css.append("@keyframes brinca{50%{transform:translateY(-7px)}}.b{animation:brinca 1.1s cubic-bezier(.77,0,.175,1) infinite}")
        return f'<g class="b">{marca("claudecode", 0, 2, 96, c)}</g>'

    datos = (("Facturación", "Comprobantes firmados y **autorizados por el SRI**", AMBAR, "#4A2F12", factura),
             ("Contabilidad", "Asientos **siempre cuadrados** y datos por empresa", CORAL, "#4D2019", balance),
             ("Bodegas", "Pedidos, **aprobaciones** y guías de remisión", CIAN, "#0F3A56", cajas),
             ("Producción", "Lotes, rendimiento y **costo por kilo**", ROSA, "#4B1840", barras),
             ("Biometría", "Huella en cada sitio, **incluso sin internet**", MENTA, "#0F4238", dedo),
             ("Agentes de IA", "**Claude Code** con pruebas y revisión", "#F09A7A", "#47231A", codigo))
    for suf, w, cols, tw, th in (("", 900, 3, 276, 226), ("-m", 450, 1, 418, 136)):
        L, g = Lienzo(w, 0, "Áreas en las que trabajo", 6, luces=(AMBAR, VIOLETA)), Parrafos()
        for i, (s, desc, col, fondo, dib) in enumerate(datos):
            x, y = 16 + (tw + 20) * (i % cols), 16 + (th + (20 if cols == 3 else 12)) * (i // cols)
            L.add(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="18" fill="{fondo}" stroke="{col}" stroke-opacity=".65" stroke-width="2"/>')
            if cols == 3:
                L.add(f'<g transform="translate({x + 22} {y + 20})">{dib(L, col)}</g>')
                g.poner(TIT, s, x + 22, y + 152, 24, tw, 0, col)
                g.poner(TXT, desc, x + 22, y + 180, 18, tw - 36, 24, CLARO, FG)
            else:
                L.add(f'<g transform="translate({x + 18} {y + 20})">{dib(L, col)}</g>')
                g.poner(TIT, s, x + 134, y + 46, 23, tw, 0, col)
                g.poner(TXT, desc, x + 134, y + 76, 18.5, tw - 146, 25, CLARO, FG)
        L.add(g.svg())
        L.h = 16 + (th + (20 if cols == 3 else 12)) * (6 // cols) - (4 if cols == 3 else -4)
        L.guardar(f"areas{suf}.svg")


def practicas():
    datos = (("Contexto versionado", "**CLAUDE.md** y **AGENTS.md** guardan las reglas de negocio y las decisiones de cada proyecto.", "book-open", AMBAR),
             ("Skills y subagentes", "Procedimientos **reutilizables** para arquitectura, interfaz, pruebas y revisión.", "brain", ROSA),
             ("Grafos de código", "El agente consulta **cómo se relaciona todo** antes de modificar algo.", "waypoints", CIAN))
    for suf, w, cols, tw, th in (("", 900, 3, 276, 250), ("-m", 450, 1, 418, 152)):
        L, g = Lienzo(w, 0, "Prácticas de trabajo con agentes", 6, luces=(CIAN, CORAL)), Parrafos()
        for i, (s, desc, ico, col) in enumerate(datos):
            x, y = 16 + (tw + 20) * (i % cols), 16 + (th + 12) * (i // cols)
            c = L.anim([(.4 + 1.8 * i, "transform:rotate(0)"), (.6 + 1.8 * i, "transform:rotate(-10deg)"), (.9 + 1.8 * i, "transform:rotate(8deg)"),
                        (1.2 + 1.8 * i, "transform:rotate(0)")], base="transform-box:fill-box;transform-origin:center;")
            L.add(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="18" fill="{PANEL}" stroke="{col}" stroke-opacity=".65" stroke-width="2"/>'
                  f'<g class="{c}"><rect x="{x + 20}" y="{y + 20}" width="56" height="56" rx="16" fill="{col}"/>{icono(ico, x + 32, y + 32, 32, BG)}</g>')
            if cols == 3:
                g.poner(TIT, s, x + 20, y + 112, 19.5, tw, 0, col)
                g.poner(TXT, desc, x + 20, y + 142, 18, tw - 34, 25, CLARO, FG)
            else:
                g.poner(TIT, s, x + 92, y + 42, 21, tw, 0, col)
                g.poner(TXT, desc, x + 92, y + 70, 18, tw - 104, 24, CLARO, FG)
        L.add(g.svg())
        L.h = 32 + (th if cols == 3 else 3 * th + 24)
        L.guardar(f"practicas{suf}.svg")


def otros_textos():
    datos = (("DConta", "Contabilidad multiempresa: cada documento genera su **asiento cuadrado** y los datos de cada empresa quedan **aislados**. Ayuda a contadores que llevan varias empresas a **cerrar el mes sin descuadres** ni trabajo repetido.",
              "scale", AMBAR, ("TypeScript", "Hono", "PostgreSQL")),
             ("DIKA Nexus", "Mensajería empresarial con canales, **videollamadas** y permisos según el organigrama. Reúne en un lugar privado lo que antes se repartía entre **WhatsApp, correo y otras herramientas**, para oficina y campo.",
              "messages-square", ROSA, ("NestJS", "React", "Expo", "PostgreSQL")),
             ("DIKA Nube", "Archivos con cuotas, **subidas reanudables** y enlaces compartidos. Da a cada persona **un espacio propio** para guardar y compartir su trabajo, aunque se corte la conexión a mitad de una subida.", "cloud-upload", CIAN, (".NET", "React", "SQL Server")),
             ("Orbe", "Mesa de ayuda donde el **historial** de cada ticket no se puede alterar. Ordena los pedidos que las áreas hacen a Sistemas, que antes llegaban por **correo y Excel**, y muestra a cada quien en qué va el suyo.", "ticket", MENTA, ("Django", "React", "SQL Server")))
    for suf, w in (("", 900), ("-m", 450)):
        L, g, y = Lienzo(w, 0, "DConta, DIKA Nexus, DIKA Nube y Orbe", 6, luces=(CIAN, VIOLETA)), Parrafos(), 16
        mov = bool(suf)
        for i, (s, desc, ico, col, tec) in enumerate(datos):
            x = 84 if mov else 112
            t = 18.5 if mov else 21
            y2 = g.poner(TIT, s, x, y + 38, 22 if mov else 26, w, 32 if mov else 34, col)
            y2 = g.poner(TXT, desc, x, y2, t, w - x - 24, t * 1.42, CLARO, FG)
            e, y3 = fila_etiquetas(tec, x, y2 - 12, w - x - 20, .85 if mov else .95, col)
            d = 48 if mov else 64
            L.add(f'<rect x="20" y="{y + 14}" width="{d}" height="{d}" rx="{d * .28:.0f}" fill="{col}"/>{icono(ico, 20 + d * .22, y + 14 + d * .22, d * .56, BG)}{e}')
            y = y3 + 10
            if i < 3:
                L.add(f'<rect x="{x}" y="{y:.0f}" width="{w - x - 24}" height="1.5" fill="{LINE}"/>')
                y += 6
        L.add(g.svg())
        L.h = round(y + 8)
        L.guardar(f"otros-detalle{suf}.svg")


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
        for i, s in enumerate(fila):
            n, col = TECNO[s], COLORES[(i + 3 * j) % 6]
            s = VISIBLE.get(s, s)
            ti = 48 if n == "dotnet" else 36
            w = 64 + 14 + TXT.ancho(s, 27) + 38
            g += f'<rect x="{x:.1f}" y="{y}" width="64" height="64" rx="18" fill="{col}"/>'
            g += (marca if n in ICONOS["marcas"] else icono)(n, x + 32 - ti / 2, y + 32 - ti / 2, ti, BG)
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
    L.guardar("facturacion.svg", "Si se cae la red, la factura **se reintenta y no se duplica**.",
              "Microservicio que firma comprobantes y los envía al SRI para **varias aplicaciones y empresas**. Trabaja con una **cola persistente** y claves de idempotencia. También emite notas de crédito y controla el saldo de cada factura.",
              ('TypeScript', 'Node.js', 'SQL Server', 'XAdES-BES'),
              "Equipos de ventas y contabilidad de **varias empresas**, que facturan desde el sistema que ya conocen.",
              "Evita **digitar dos veces** en el portal del SRI. El cliente recibe por correo su factura ya autorizada.")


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
    L.guardar("abastecimiento.svg", "Del pedido en campo a la recepción, con **cada aprobación registrada**.",
              "Controla presupuesto, **doble aprobación**, lotes, guías de remisión y facturas entre una bodega central y las de cada campo. Las versiones nuevas entran con **despliegue azul/verde**, sin interrumpir a nadie.",
              ('.NET', 'EF Core', 'SQL Server', 'GitHub Actions', 'IIS'),
              "Bodegueros, cocineros, supervisores y gerentes de campo, muchos en zonas con **mala conexión**.",
              "Cada persona ve **qué espera su respuesta** y cada producto se puede rastrear desde la bodega hasta el campamento.")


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
    L.guardar("costeo.svg", "Cuánto **cuesta** y cuánto **deja** cada kilo.",
              "**Reemplazó las hojas de Excel** de una planta cárnica: el lote nace del XML de la factura de compra y el sistema calcula rendimiento, merma, costo y margen por corte. También construí el **costeo por turno y lote** de una planta de agua embotellada.",
              ('.NET', 'Clean Architecture', 'React', 'Playwright'),
              "Personal de planta, compras y gerencia, que antes armaba estas cuentas en **hojas de cálculo**.",
              "Permite poner precios con el **costo real** a la vista y detectar dónde se pierde producto.")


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
    L.guardar("biometria.svg", "Sigue registrando **aunque no haya internet**.",
              "Un agente local lee los equipos de huella de cada sitio y envía los registros **al instante**. Si se corta la conexión, los guarda y los **sincroniza al volver**. La web muestra quién comió, dónde y en qué horario.",
              ('.NET', 'Python', 'PostgreSQL', 'ZKTeco'),
              "Trabajadores que comen en **nueve comedores** y el personal que los atiende y factura el servicio.",
              "Basta con **poner el dedo**: evita comidas duplicadas y respalda cada consumo que se cobra.")


if __name__ == "__main__":
    TIT, TXT = Letra(sys.argv[1], wght=780, wdth=118), Letra(sys.argv[1], wght=560, wdth=100)
    MONO = Letra(sys.argv[2], wght=500)
    noche = tema("#1A1440", "#2A2160", "#5A4DA0", LIMA)
    for f, t in ((portada, noche), (impacto, noche), (agentes, noche), (tecnologias, noche), (presentacion, noche), (areas, noche), (practicas, noche), (otros, noche), (otros_textos, noche),
                 (terminal, tema("#2E1620", "#44222E", "#8A4B52", LIMA, "#E6C3BC")),
                 (facturacion, tema("#33170F", "#4E2718", "#95593A", AMBAR, "#EBCDB8")),
                 (abastecimiento, tema("#0B2440", "#143A5E", "#35719C", CIAN, "#B9DAEE")),
                 (costeo, tema("#34103A", "#4E1D56", "#8E4C98", ROSA, "#E8C3EA")),
                 (biometria, tema("#0A2E2C", "#124844", "#2F8076", MENTA, "#B5E3D6"))):
        globals().update(t)
        f()
    etiquetas()
    secciones()
