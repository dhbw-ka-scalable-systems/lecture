#!/usr/bin/env python3
"""Data charts of session 1 (Grundlagen Systemdesign).

PlantUML cannot draw curves, so the charts of this session are generated here and committed:
each chart is written to Material/Slides/media/01_<name>.svg (the readable source of the figure)
and converted to 01_<name>.pdf, which the slides include.

    python3 tools/charts_01.py              # all charts
    python3 tools/charts_01.py usl fanout   # only these (names = function names below)

Needs Python 3 (standard library only) and rsvg-convert (librsvg) for the PDF step.
A run that changes nothing leaves the files untouched, so git only shows charts that really changed.
After changing a chart: run this script, build the deck, look at the slide, commit .svg and .pdf.

Rules the charts follow: curves come from the formulas and numbers on the slides; a chart that is
only schematic says "schematisch" in the figure; labels sit in text ink next to the marks, never in
the series color; at most three series colors (blue, orange, aqua) plus gray for reference lines.
"""
import math
import shutil
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "Material" / "Slides" / "media"

INK, SEC, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9a9a9a"
W, H = 1200, 600
FS = 1.15  # type scale: labels land at roughly 8pt on the slide


class Svg:
    def __init__(self, title, desc, w=W, h=H):
        self.w, self.h = w, h
        self.p = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="title desc" lang="de">',
            f'  <title id="title">{escape(title)}</title>',
            f'  <desc id="desc">{escape(desc)}</desc>',
            '  <g font-family="Arial, Helvetica, sans-serif">',
        ]

    def add(self, s):
        self.p.append("    " + s)

    def text(self, x, y, s, size=26, fill=INK, anchor="start", weight=None, style=None):
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        wgt = f' font-weight="{weight}"' if weight else ""
        st = f' font-style="{style}"' if style else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size * FS:.0f}" fill="{fill}"{a}{wgt}{st}>{escape(s)}</text>')

    def line(self, x1, y1, x2, y2, stroke=AXIS, width=2, dash=None, cap="butt"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                 f'stroke-width="{width}" stroke-linecap="{cap}"{d}/>')

    def path(self, pts, stroke=BLUE, width=5, fill="none", dash=None, close_to=None, opacity=None):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        if close_to is not None:
            d += f" L{pts[-1][0]:.1f} {close_to:.1f} L{pts[0][0]:.1f} {close_to:.1f} Z"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' fill-opacity="{opacity}"' if opacity else ""
        self.add(f'<path d="{d}" fill="{fill}"{op} stroke="{stroke}" stroke-width="{width}" '
                 f'stroke-linejoin="round" stroke-linecap="round"{da}/>')

    def rect(self, x, y, w, h, fill=BLUE, rx=0, stroke=None, sw=2, opacity=None):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        op = f' fill-opacity="{opacity}"' if opacity else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{op}{st}/>')

    def dot(self, x, y, r=9, fill=BLUE, ring="#fafafa"):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{ring}" stroke-width="4"/>')

    def key(self, x, y, color, label, size=26, dash=None):
        """Short line key plus label in text ink (text never wears the series color)."""
        self.line(x, y - size * 0.32, x + 44, y - size * 0.32, stroke=color, width=6, dash=dash, cap="round")
        self.text(x + 58, y, label, size=size)

    def save(self, name):
        """Write <name>.svg and <name>.pdf; skip both when the SVG is unchanged (the PDF carries a timestamp)."""
        svg = "\n".join(self.p + ["  </g>", "</svg>", ""])
        f, pdf = OUT / f"{name}.svg", OUT / f"{name}.pdf"
        if f.exists() and pdf.exists() and f.read_text(encoding="utf-8") == svg:
            print("unchanged", name)
            return
        f.write_text(svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf), str(f)], check=True)
        print("wrote    ", name)


def axes(s, x0, y0, x1, y1, xlabel=None, ylabel=None, xoff=78):
    """x0,y0 = origin (bottom left), x1 = right end, y1 = top."""
    s.line(x0, y0, x1, y0, AXIS, 2)
    s.line(x0, y0, x0, y1, AXIS, 2)
    if xlabel:
        s.text(x1, y0 + xoff, xlabel, size=26, fill=SEC, anchor="end")
    if ylabel:
        s.text(x0, y1 - 22, ylabel, size=26, fill=SEC)


# ---------------------------------------------------------------- 1 performance vs. scaling problem
def performance_vs_skalierung():
    s = Svg("Performance- oder Skalierungsproblem",
            "Schematische Antwortzeit über der Last mit einer Zielwert-Linie. Beim Performance-Problem liegt "
            "die Antwortzeit schon für einen einzelnen Nutzer über dem Zielwert. Beim Skalierungsproblem "
            "liegt sie für einen Nutzer weit darunter und überschreitet den Zielwert erst unter Last.")
    x0, y0, x1, y1 = 110, 500, 1150, 70
    sx = lambda v: x0 + v * (x1 - x0)
    sy = lambda v: y0 - v * (y0 - y1)
    for g in (0.25, 0.5, 0.75, 1.0):
        s.line(x0, sy(g), x1, sy(g), GRID, 2)
    axes(s, x0, y0, x1, y1, "Last (Requests pro Sekunde) →", "Antwortzeit")
    target = 0.45
    s.line(x0, sy(target), x1, sy(target), SEC, 3, dash="12 8")
    n = 120
    perf = [(sx(i / n), sy(0.70 + 0.05 * i / n)) for i in range(n + 1)]
    scal = [(sx(i / n), sy(0.10 + 0.85 * (i / n) ** 5)) for i in range(n + 1)]
    s.path(perf, ORANGE)
    s.path(scal, BLUE)
    s.dot(*perf[0], fill=ORANGE)
    s.dot(*scal[0], fill=BLUE)
    xc = ((target - 0.10) / 0.85) ** 0.2
    s.dot(sx(xc), sy(target), fill=BLUE)
    s.text(sx(xc) - 18, sy(target) - 18, "ab hier zu langsam", size=26, anchor="end")
    s.text(x0 + 16, sy(target) - 14, "Zielwert", size=26)
    s.text(sx(0.03), sy(0.70) - 62, "Performance-Problem", size=30, weight=700)
    s.text(sx(0.03), sy(0.70) - 22, "schon für einen einzelnen Nutzer langsam", size=26)
    s.text(sx(0.03), sy(0.10) - 66, "Skalierungsproblem", size=30, weight=700)
    s.text(sx(0.03), sy(0.10) - 26, "schnell für einen Nutzer, langsam unter Last", size=26)
    s.text(x0, y0 + 36, "ein Nutzer", size=26, fill=SEC)
    s.text(x0, y0 + 88, "schematisch", size=22, fill=SEC, style="italic")
    s.save("01_performance_vs_skalierung")


# ---------------------------------------------------------------- 2 load profile
def lastprofil():
    def load(t):
        g = lambda mu, sig, a: a * math.exp(-0.5 * ((t - mu) / sig) ** 2)
        return 0.12 + g(12.5, 3.2, 0.33) + g(20.3, 1.25, 0.90)

    n = 240
    ts = [24 * i / n for i in range(n + 1)]
    vals = [load(t) for t in ts]
    avg = sum(vals) / len(vals)
    peak = max(vals)
    ratio = peak / avg
    s = Svg("Lastprofil eines Tages mit Spitze und Durchschnitt",
            "Schematischer Tagesverlauf der Requests pro Sekunde in einem Webshop: nachts wenig, tagsüber "
            f"mehr, abends eine kurze Spitze. Die Spitze liegt beim rund {ratio:.0f}-Fachen des Durchschnitts. "
            "Ausgelegt wird auf die Spitze; ohne Elastizität ist die Kapazität darüber den größten Teil des "
            "Tages bezahlt, aber ungenutzt.")
    x0, y0, x1, y1 = 110, 500, 1150, 70
    top = peak * 1.12
    sx = lambda t: x0 + t / 24 * (x1 - x0)
    sy = lambda v: y0 - v / top * (y0 - y1)
    axes(s, x0, y0, x1, y1, None, "Requests pro Sekunde")
    for h in (0, 6, 12, 18, 24):
        s.line(sx(h), y0, sx(h), y0 + 8, AXIS, 2)
        s.text(sx(h), y0 + 38, f"{h} Uhr", size=26, fill=SEC, anchor="middle" if 0 < h < 24 else ("start" if h == 0 else "end"))
    pts = [(sx(t), sy(v)) for t, v in zip(ts, vals)]
    s.path(pts, "none", 0, fill=BLUE, close_to=y0, opacity=0.10)
    s.line(x0, sy(avg), x1, sy(avg), SEC, 3, dash="12 8")
    s.line(x0, sy(peak), x1, sy(peak), SEC, 3, dash="12 8")
    s.path(pts, BLUE)
    s.text(x0 + 16, sy(avg) - 14, "Durchschnitt", size=26)
    s.text(x0 + 16, sy(peak) - 14, f"Spitze: rund das {ratio:.0f}-Fache des Durchschnitts", size=26)
    tp = ts[vals.index(peak)]
    s.dot(sx(tp), sy(peak), fill=BLUE)
    s.text(sx(tp) - 150, sy(peak) + 62, "Darauf wird ausgelegt", size=28, weight=700, anchor="end")
    s.text(sx(1.0), sy(peak * 0.62), "ohne Elastizität: bezahlt, aber ungenutzt", size=26)
    s.text(x0, y0 + 88, "schematisch: ein Tag im Webshop", size=22, fill=SEC, style="italic")
    s.save("01_lastprofil")


# ---------------------------------------------------------------- 3 p99: distribution and fan-out
def antwortzeit_verteilung():
    s = Svg("Antwortzeit ist eine Verteilung",
            "Schematische Verteilung der Antwortzeiten mit langem rechten Rand. Der Median p50 liegt links "
            "vom Mittelwert, weil wenige sehr langsame Requests den Mittelwert nach rechts ziehen; p99 liegt "
            "weit rechts, 1 Prozent der Requests ist noch langsamer.")
    sig = 0.67
    pdf = lambda x: math.exp(-(math.log(x)) ** 2 / (2 * sig * sig)) / (x * sig * math.sqrt(2 * math.pi))
    x0, y0, x1, y1 = 110, 470, 1150, 110
    xmax = 5.6
    nb = 56
    bw = xmax / nb
    dens = [pdf((i + 0.5) * bw) for i in range(nb)]
    top = max(dens) * 1.08
    sx = lambda v: x0 + v / xmax * (x1 - x0)
    sy = lambda v: y0 - v / top * (y0 - y1)
    axes(s, x0, y0, x1, y1, "Antwortzeit →", "Anzahl Requests", xoff=52)
    pw = (x1 - x0) / nb
    for i, d in enumerate(dens):
        hgt = y0 - sy(d)
        if hgt > 1:
            s.rect(x0 + i * pw + 2, y0 - hgt, pw - 4, hgt, BLUE, rx=3)
    p50, mean, p99v = 1.0, math.exp(sig * sig / 2), math.exp(2.3263 * sig)
    for v in (p50, mean, p99v):
        s.line(sx(v), y0, sx(v), y1 + 20, SEC, 3, dash="12 8")
    s.text(sx(p50) - 10, y1 + 8, "p50", size=28, anchor="end", weight=700)
    s.text(sx(mean) + 10, y1 + 8, "Mittelwert", size=28, weight=700)
    s.text(sx(p99v), y1 + 8, "p99", size=28, anchor="middle", weight=700)
    s.text(sx(mean) + 150, sy(top * 0.62), "wenige sehr langsame Requests", size=26)
    s.text(sx(mean) + 150, sy(top * 0.62) + 34, "ziehen den Mittelwert nach rechts", size=26)
    s.text(sx(p99v) + 14, y0 - 60, "1 % ist noch", size=26)
    s.text(sx(p99v) + 14, y0 - 26, "langsamer", size=26)
    s.text(x0, y0 + 96, "schematisch", size=22, fill=SEC, style="italic")
    s.save("01_antwortzeit_verteilung")


def fanout():
    f = lambda n: 1 - 0.99 ** n
    s = Svg("Fan-out verstärkt Ausreißer",
            "Anteil der Seitenaufrufe, die auf mindestens einen p99-Ausreißer warten, als Funktion der Anzahl "
            "Backend-Aufrufe pro Seite, berechnet als 1 minus 0,99 hoch n: rund 10 Prozent bei 10 Aufrufen, "
            "39 Prozent bei 50 Aufrufen, 63 Prozent bei 100 Aufrufen.")
    x0, y0, x1, y1 = 130, 470, 1150, 110
    sx = lambda n: x0 + (n / 100) * (x1 - x0)
    sy = lambda v: y0 - v / 0.70 * (y0 - y1)
    for g in (0.2, 0.4, 0.6):
        s.line(x0, sy(g), x1, sy(g), GRID, 2)
        s.text(x0 - 14, sy(g) + 9, f"{int(g * 100)} %", size=24, fill=SEC, anchor="end")
    s.text(x0 - 14, y0 + 9, "0 %", size=24, fill=SEC, anchor="end")
    axes(s, x0, y0, x1, y1, "Backend-Aufrufe pro Seite", "Seitenaufrufe, die auf mindestens einen p99-Ausreißer warten")
    for n in (1, 25, 50, 75, 100):
        s.line(sx(n), y0, sx(n), y0 + 8, AXIS, 2)
        s.text(sx(n), y0 + 36, str(n), size=24, fill=SEC, anchor="middle")
    s.path([(sx(n), sy(f(n))) for n in range(1, 101)], ORANGE)
    for n, lab, dx, dy, anc in ((10, "10 Aufrufe: 10 %", 20, 34, "start"), (50, "50 Aufrufe: 39 %", 20, 36, "start"),
                                (100, "100 Aufrufe: 63 %", -10, -24, "end")):
        s.dot(sx(n), sy(f(n)), fill=ORANGE)
        s.text(sx(n) + dx, sy(f(n)) + dy, lab, size=28, anchor=anc, weight=700)
    s.text(x0, y0 + 116, "berechnet: 1 − 0,99ⁿ", size=22, fill=SEC, style="italic")
    s.save("01_fanout")


# ---------------------------------------------------------------- 4 USL
def usl():
    sig, kap = 0.05, 0.005
    amd = lambda n: n / (1 + sig * (n - 1))
    u = lambda n: n / (1 + sig * (n - 1) + kap * n * (n - 1))
    npk = math.sqrt((1 - sig) / kap)
    de = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
    s = Svg("Speedup über Knoten: linear, Amdahl und Universal Scalability Law",
            "Speedup über der Anzahl Knoten von 1 bis 100. Die ideale Linie steigt linear. Amdahl mit 5 Prozent "
            f"seriellem Anteil (Contention) flacht ab, erreicht {de(amd(100))} bei 100 Knoten und hat die Grenze 20. "
            "Das Universal Scalability Law mit zusätzlichem Coherency-Koeffizienten 0,005 erreicht sein Maximum "
            f"von rund {de(u(npk))} bei rund {npk:.0f} Knoten und sinkt danach: {de(u(10))} bei 10 Knoten, "
            f"{de(u(30))} bei 30 Knoten, {de(u(100))} bei 100 Knoten.")
    x0, y0, x1, y1 = 110, 462, 850, 70
    ymax = 22
    sx = lambda n: x0 + (n - 1) / 99 * (x1 - x0)
    sy = lambda v: y0 - v / ymax * (y0 - y1)
    for g in (5, 10, 15, 20):
        s.line(x0, sy(g), x1, sy(g), GRID, 2)
        s.text(x0 - 14, sy(g) + 9, str(g), size=24, fill=SEC, anchor="end")
    s.text(x0 - 14, y0 + 9, "0", size=24, fill=SEC, anchor="end")
    axes(s, x0, y0, x1, y1, "Anzahl Knoten", "Speedup (Durchsatz als Vielfaches eines Knotens)")
    for n in (1, 20, 40, 60, 80, 100):
        s.line(sx(n), y0, sx(n), y0 + 8, AXIS, 2)
        s.text(sx(n), y0 + 36, str(n), size=24, fill=SEC, anchor="middle")
    s.path([(sx(n), sy(n)) for n in (1, ymax)], SEC, 3, dash="12 8")
    s.path([(sx(n), sy(amd(n))) for n in range(1, 101)], BLUE)
    s.path([(sx(n), sy(u(n))) for n in range(1, 101)], ORANGE)
    s.dot(sx(100), sy(amd(100)), fill=BLUE)
    s.dot(sx(100), sy(u(100)), fill=ORANGE)
    s.dot(sx(npk), sy(u(npk)), fill=ORANGE)
    lx = x1 + 26
    s.text(sx(ymax) + 14, y1 + 14, "linear (ideal)", size=26)
    s.text(lx, sy(amd(100)) - 10, f"Amdahl: {de(amd(100))}", size=28, weight=700)
    s.text(lx, sy(amd(100)) + 22, "nur Contention", size=24)
    s.text(lx, sy(amd(100)) + 52, "(5 % seriell),", size=24)
    s.text(lx, sy(amd(100)) + 82, "Grenze 20-fach", size=24)
    s.text(lx, sy(u(100)) - 96, f"USL: {de(u(100))}", size=28, weight=700)
    s.text(lx, sy(u(100)) - 64, "zusätzlich Coherency:", size=24)
    s.text(lx, sy(u(100)) - 34, "Abgleich jeder mit jedem", size=24)
    s.line(sx(npk) + 10, sy(u(npk)) - 10, sx(36) - 10, sy(8.0), SEC, 2)
    s.text(sx(36), sy(9.2), f"Maximum bei rund {npk:.0f} Knoten,", size=24)
    s.text(sx(36), sy(9.2) + 30, "danach sinkt der Speedup", size=24)
    s.text(x0, y0 + 116, "berechnet mit 5 % seriellem Anteil (Contention) und Coherency-Koeffizient 0,005",
           size=22, fill=SEC, style="italic")
    s.save("01_usl")


# ---------------------------------------------------------------- 5 latencies on a log scale
def latenzen():
    global FS
    keep, FS = FS, 1.0   # flat canvas: this chart is scaled up by its width instead
    rows = [
        ("L1-Cache-Zugriff", 1e-9, None, "1 ns", "1 Sekunde"),
        ("RAM-Zugriff", 100e-9, None, "100 ns", "1 Minute 40 Sekunden"),
        ("1 MB sequenziell aus dem RAM", 3e-6, None, "3 µs", "50 Minuten"),
        ("Zufälliger Lesezugriff SSD", 10e-6, 100e-6, "10–100 µs", "3 bis 28 Stunden"),
        ("Roundtrip im selben Rechenzentrum", 0.5e-3, None, "0,5 ms", "knapp 6 Tage"),
        ("Roundtrip Europa – US-Westküste", 150e-3, None, "150 ms", "fast 5 Jahre"),
    ]
    s = Svg("Latenzen auf logarithmischer Skala",
            "Sechs Operationen von 1 Nanosekunde bis 150 Millisekunden auf einer logarithmischen Achse. "
            "Daneben derselbe Maßstab, wenn ein L1-Cache-Zugriff eine Sekunde dauern würde: RAM-Zugriff "
            "1 Minute 40 Sekunden, 1 MB aus dem RAM 50 Minuten, SSD 3 bis 28 Stunden, Roundtrip im "
            "Rechenzentrum knapp 6 Tage, Roundtrip Europa – US-Westküste fast 5 Jahre.", h=450)
    xl, x0, x1 = 436, 454, 754
    lo, hi = -9, 0
    sx = lambda v: x0 + (math.log10(v) - lo) / (hi - lo) * (x1 - x0)
    ytop, ybot = 84, 372
    for e, lab in ((-9, "1 ns"), (-6, "1 µs"), (-3, "1 ms"), (0, "1 s")):
        s.line(sx(10 ** e), ytop - 10, sx(10 ** e), ybot, GRID, 2)
        s.text(sx(10 ** e), ybot + 34, lab, size=24, fill=SEC, anchor="middle")
    for e in (-8, -7, -5, -4, -2, -1):
        s.line(sx(10 ** e), ybot - 8, sx(10 ** e), ybot, AXIS, 2)
    s.line(x0, ybot, x1, ybot, AXIS, 2)
    s.text(x0, 44, "Dauer, logarithmisch", size=24, fill=SEC)
    s.text(882, 44, "Wäre 1 ns eine Sekunde:", size=24, fill=SEC, weight=700)
    step = (ybot - ytop - 34) / (len(rows) - 1)
    for i, (name, v, v2, lab, human) in enumerate(rows):
        y = ytop + 14 + i * step
        s.text(xl, y + 9, name, size=26, anchor="end")
        s.line(x0, y, sx(v2 or v), y, BLUE, 6, cap="round")
        if v2:
            s.line(sx(v), y, sx(v2), y, BLUE, 16, cap="round")
        else:
            s.dot(sx(v), y, fill=BLUE)
        s.text(sx(v2 or v) + 22, y + 9, lab, size=26)
        s.text(882, y + 9, human, size=24, weight=700)
    s.text(x0, ybot + 72, "Werte der Tabelle, gerundet; jeder Teilstrich ist Faktor 10", size=22, fill=SEC, style="italic")
    s.save("01_latenzen")
    FS = keep


# ---------------------------------------------------------------- 6 rate limit
def rate_limit():
    vals = [40, 45, 40, 50, 180, 190, 185, 175, 50, 45, 40, 45]
    limit = 100
    s = Svg("Rate Limiting: Requests eines Clients gegen das Limit",
            "Schematische Requests pro Minute eines einzelnen Partners über zwölf Minuten. Das Limit liegt "
            "bei 100 Requests pro Minute. In den Minuten 5 bis 8 springt der Partner auf 175 bis 190 Requests "
            "pro Minute; der Anteil über dem Limit wird mit 429 Too Many Requests abgelehnt.")
    x0, y0, x1, y1 = 110, 480, 1150, 110
    ymax = 200
    sy = lambda v: y0 - v / ymax * (y0 - y1)
    for g in (50, 150, 200):
        s.line(x0, sy(g), x1, sy(g), GRID, 2)
    for g in (0, 50, 100, 150, 200):
        s.text(x0 - 14, sy(g) + 9, str(g), size=24, fill=SEC, anchor="end")
    axes(s, x0, y0, x1, y1, "Minute", "Requests pro Minute, ein Partner")
    slot = (x1 - x0) / len(vals)
    bw = 46
    for i, v in enumerate(vals):
        x = x0 + i * slot + (slot - bw) / 2
        ok = min(v, limit)
        if v > limit:
            s.rect(x, sy(ok), bw, y0 - sy(ok), BLUE)
            s.rect(x, sy(v), bw, sy(limit) - sy(v) - 4, ORANGE, rx=6)
            s.rect(x, sy(v) + 8, bw, sy(limit) - sy(v) - 12, ORANGE)
        else:
            s.rect(x, sy(ok), bw, y0 - sy(ok), BLUE, rx=6)
            s.rect(x, sy(ok) + 8, bw, y0 - sy(ok) - 8, BLUE)
        s.text(x + bw / 2, y0 + 34, str(i + 1), size=24, fill=SEC, anchor="middle")
    s.line(x0, sy(limit), x1, sy(limit), SEC, 3, dash="12 8")
    s.text(x0 + 14, sy(limit) - 14, "Limit: 100 pro Minute", size=26)
    # legend (two series) above the plot
    s.rect(x0 + 330, 34, 26, 26, BLUE, rx=4)
    s.text(x0 + 368, 56, "beantwortet", size=26)
    s.rect(x0 + 560, 34, 26, 26, ORANGE, rx=4)
    s.text(x0 + 598, 56, "abgelehnt: 429 Too Many Requests", size=26)
    s.text(x0, y0 + 96, "schematisch", size=22, fill=SEC, style="italic")
    s.save("01_rate_limit")


# ---------------------------------------------------------------- 7 queue levels a load peak
def queue_lastspitze():
    n = 120
    cap = 80.0
    arr = []
    for i in range(n + 1):
        t = i / n
        arr.append(40 + 130 * math.exp(-0.5 * ((t - 0.30) / 0.055) ** 2))
    back, proc, q = 0.0, [], []
    for a in arr:
        done = min(cap, a + back)
        back = max(0.0, back + a - done)
        proc.append(done)
        q.append(back)
    s = Svg("Eine Queue glättet die Lastspitze",
            "Zwei Diagramme über derselben Zeitachse, schematisch. Oben: Die eingehenden Mail-Aufträge pro "
            "Sekunde haben eine kurze Spitze weit über der Kapazität der Worker; die verarbeiteten "
            "Aufträge steigen nur bis zur Kapazität und bleiben dort, bis die Queue leer ist. Ohne Queue "
            "wäre die Spitze Überlast. Unten: Die Anzahl der Aufträge in der Queue wächst während der "
            "Spitze und wird danach abgearbeitet.")
    x0, x1 = 110, 1150
    sx = lambda i: x0 + i / n * (x1 - x0)
    # top panel
    y0, y1 = 300, 60
    ymax = 185
    sy = lambda v: y0 - v / ymax * (y0 - y1)
    axes(s, x0, y0, x1, y1, None, "Mail-Aufträge pro Sekunde")
    s.line(x0, sy(cap), x1, sy(cap), SEC, 3, dash="12 8")
    s.text(x1, sy(cap) - 14, "Kapazität der Worker", size=26, anchor="end")
    s.path([(sx(i), sy(v)) for i, v in enumerate(arr)], BLUE)
    s.path([(sx(i), sy(v)) for i, v in enumerate(proc)], ORANGE)
    ipk = arr.index(max(arr))
    s.key(sx(ipk) + 70, sy(max(arr)) + 26, BLUE, "eingehend")
    iend = max(i for i, v in enumerate(q) if v > 0.5)
    s.key(sx(ipk) + 70, sy(max(arr)) + 66, ORANGE, "verarbeitet")
    s.text(sx(ipk) - 96, sy(135), "ohne Queue:", size=26, anchor="end")
    s.text(sx(ipk) - 96, sy(135) + 34, "Überlast", size=26, anchor="end")
    # bottom panel
    y0b, y1b = 520, 390
    qmax = max(q) * 1.15
    syb = lambda v: y0b - v / qmax * (y0b - y1b)
    axes(s, x0, y0b, x1, y1b, "Zeit →", "Aufträge in der Queue", xoff=52)
    pts = [(sx(i), syb(v)) for i, v in enumerate(q)]
    s.path(pts, "none", 0, fill=AQUA, close_to=y0b, opacity=0.18)
    s.path(pts, AQUA)
    iq = q.index(max(q))
    s.text(sx(iq) - 150, syb(max(q) * 0.55), "Queue wächst", size=24, anchor="end")
    s.text(sx(iq) + 110, syb(max(q) * 0.62), "wird abgearbeitet", size=24)
    s.text(sx(iend) + 16, y0b - 14, "leer: alles nachgeholt", size=24)
    s.text(x0, y0b + 52, "schematisch", size=22, fill=SEC, style="italic")
    s.save("01_queue_lastspitze")


# ---------------------------------------------------------------- 8 queue vs. log
def queue_vs_log():
    s = Svg("Queue und Log im Vergleich",
            "Oben eine Queue: verarbeitete Nachrichten sind gelöscht, ein Worker nimmt die nächste von "
            "vorn. Unten ein Log mit den Offsets 0 bis 9: alle Ereignisse bleiben gespeichert, jeder "
            "Konsument merkt sich seine eigene Position. Die Status-Anzeige steht bei Offset 9, die Reports "
            "bei Offset 5, und eine neu hinzugekommene Betrugserkennung beginnt bei Offset 0.")
    cw, ch, gap = 68, 66, 8
    xs = 30
    cell = lambda i: xs + i * (cw + gap)
    # ---- queue
    yq = 96
    s.text(xs, 60, "Queue: Nachricht ist nach der Verarbeitung weg", size=30, weight=700)
    for i in range(10):
        if i < 6:
            s.rect(cell(i), yq, cw, ch, "none", rx=8, stroke=AXIS, sw=2)
        else:
            s.rect(cell(i), yq, cw, ch, BLUE, rx=8)
            s.text(cell(i) + cw / 2, yq + 43, f"N{i + 1}", size=26, fill="#ffffff", anchor="middle", weight=700)
    s.text(cell(0), yq + ch + 36, "verarbeitet und gelöscht", size=24, fill=SEC)
    s.text(cell(6), yq + ch + 36, "warten auf einen Worker", size=24)
    s.text(cell(10) + 14, yq + 43, "← neue Mail-Aufträge", size=26, fill=SEC)
    # ---- log
    yl = 340
    s.text(xs, yl - 36, "Log: Ereignisse bleiben, jeder Konsument merkt sich seinen Offset", size=30, weight=700)
    for i in range(10):
        s.rect(cell(i), yl, cw, ch, ORANGE, rx=8)
        s.text(cell(i) + cw / 2, yl + 43, str(i), size=26, fill="#ffffff", anchor="middle", weight=700)
    s.text(cell(10) + 14, yl + 43, "← neue Bestell-Ereignisse", size=26, fill=SEC)

    def pointer(i, row, label, anchor="middle"):
        x = cell(i) + cw / 2
        y = yl + ch + 10
        yt = yl + ch + 60 + row * 46
        s.line(x, y, x, yt - 28, INK, 3)
        s.add(f'<path d="M{x - 9:.1f} {y + 12:.1f} L{x:.1f} {y:.1f} L{x + 9:.1f} {y + 12:.1f}" fill="none" '
              f'stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        s.text(x if anchor == "middle" else x - 18, yt, label, size=24, anchor=anchor)

    pointer(0, 0, "neu: Betrugserkennung ab 0", anchor="start")
    pointer(5, 1, "Reports stehen bei 5")
    pointer(9, 0, "Status-Anzeige steht bei 9")
    s.save("01_queue_vs_log")


ALL = {f.__name__: f for f in (performance_vs_skalierung, lastprofil, antwortzeit_verteilung, fanout, usl, latenzen, rate_limit,
                               queue_lastspitze, queue_vs_log)}

if __name__ == "__main__":
    if not shutil.which("rsvg-convert"):
        sys.exit("rsvg-convert not found: install librsvg (it also ships in the CI container)")
    unknown = [n for n in sys.argv[1:] if n not in ALL]
    if unknown:
        sys.exit(f"unknown chart(s): {', '.join(unknown)}; available: {', '.join(ALL)}")
    for name in (sys.argv[1:] or ALL):
        ALL[name]()
