"""Draw the README technical plates. Run via docs/figures.py from the repo root.

Labels use the web project's locked Outfit and Inter fonts. Outline each glyph
once per weight so the layout survives image proxies and missing system fonts.
"""
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

INK, SEA, JADE = "#063f40", "#006962", "#007b70"
MINT, ICE, PAPER = "#92ebce", "#dff8ee", "#fff7e8"
OCHRE, WHITE = "#904513", "#ffffff"
MUTED = "#365f60"


@lru_cache(None)
def face(family, weight):
    root = Path("apps/web/node_modules/@fontsource-variable") / family / "files"
    font = TTFont(root / f"{family}-latin-wght-normal.woff2")
    font = instantiateVariableFont(font, {"wght": weight})
    return font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


class Plate:
    def __init__(self, height, title, description, ground):
        self.height, self.title, self.description = height, title, description
        self.defs = {}
        self.parts = []
        self.box(0, 0, 1160, height, ground, 30)

    def add(self, element):
        self.parts.append(element)

    def box(self, x, y, w, h, fill, r=18, stroke="none"):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>')

    def path(self, d, color, w=3, fill="none", dash=False):
        style = ' stroke-dasharray="8 9"' if dash else ""
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{w}" '
                 f'fill="{fill}"{style}/>')

    def dot(self, x, y, r, fill):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

    def label(self, x, y, value, size, color=INK, bold=False, center=False, limit=None):
        family, weight = ("outfit", 650) if bold else ("inter", 500)
        glyphs, cmap, units = face(family, weight)
        scale = size / units
        uses, advance = [], 0
        for char in value:
            name = cmap[ord(char)]
            gid = f"{family[0]}{ord(char)}"
            if char != " ":
                if gid not in self.defs:
                    pen = SVGPathPen(glyphs, ntos=lambda n: str(round(n)))
                    glyphs[name].draw(pen)
                    self.defs[gid] = f'<path id="{gid}" d="{pen.getCommands()}"/>'
                uses.append(f'<use xlink:href="#{gid}" x="{advance}"/>')
            advance += round(glyphs[name].width)
        width = advance * scale
        left = x - width / 2 if center else x
        assert left >= 0 and left + width < 1160 and (not limit or width <= limit), (value, width)
        self.add(f'<g fill="{color}" transform="translate({left:.2f} {y}) scale({scale:.7f} {-scale:.7f})">'
                 f'<title>{escape(value)}</title>{"".join(uses)}</g>')

    def arrow(self, x, y, length, color=SEA, down=False, dashed=False):
        self.add(f'<g transform="translate({x} {y}) rotate({90 if down else 0})">')
        self.path(f"M0 0H{length-5}", color, 3, dash=dashed)
        self.path(f"M{length-11} -6l10 6 -10 6", color, 3)
        self.add("</g>")

    def lungs(self, x, y, scale):
        # Paired layers and branching airways echo the paper anatomy cover.
        self.add(f'<g transform="translate({x} {y}) scale({scale})">')
        for sign in (-1, 1):
            self.add(f'<g transform="scale({sign} 1)">')
            self.path("M8 49Q12 4 30 6C60 10 89 118 56 109Q4 98 8 49Z", "none", 0, INK)
            self.path("M11 50Q20 7 33 16Q55 33 66 86Q35 80 11 50", "none", 0, JADE)
            self.path("M10 50Q38 58 63 101Q45 91 25 85Q9 77 10 50", "none", 0, "#57b49c")
            self.path("M13 61Q48 84 56 103Q15 92 13 61", "none", 0, "#b4e6c8")
            self.path("M0 0V27Q0 36 15 43Q35 52 45 80", PAPER, 7)
            self.path("M19 45L28 29M27 51Q45 51 53 63M36 63L29 74M44 79L52 83", PAPER, 3)
            self.add("</g>")
        self.add("</g>")

    def icon(self, x, y, kind, color=SEA):
        shapes = {
            "screen": "M3 6H45V39H3ZM3 16H45M10 11H11M17 11H18M11 30H17L21 23L26 34L31 27H38",
            "lock": "M6 20H42V44H6ZM14 20V13A10 10 0 0 1 34 13V20M24 29V35",
            "db": "M5 11A19 7 0 1 1 43 11A19 7 0 1 1 5 11V36A19 7 0 0 0 43 36V11M5 23A19 7 0 0 0 43 23",
            "cloud": "M8 38A9 9 0 0 1 12 20A13 13 0 0 1 37 23A8 8 0 0 1 37 38ZM32 7V3M40 11L44 7M43 18H47",
            "topic": "M3 7H45V36H21L10 44V36H3ZM13 17H35M13 26H27",
            "api": "M14 12L3 24L14 36M34 12L45 24L34 36M29 5L19 43",
            "chart": "M4 4V43H46M11 31L21 19L29 26L42 10M32 10H42V20",
            "features": "M5 10H43M5 24H43M5 38H43M16 5V15M33 19V29M20 33V43",
            "tree": "M24 5V13M10 20V13H38V20M10 29V34M3 42V34H17V42M38 29V42",
            "book": "M24 12Q14 5 3 8V38Q14 35 24 42Q34 35 45 38V8Q34 5 24 12V42",
        }
        self.add(f'<g transform="translate({x} {y})">')
        self.path(shapes[kind], color, 3.2)
        if kind == "tree":
            for u, v in [(24, 5), (10, 24), (38, 24), (3, 42), (17, 42), (38, 42)]:
                self.dot(u, v, 4, color)
        self.add("</g>")

    def save(self, name):
        content = [
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="1160" height="{self.height}" viewBox="0 0 1160 {self.height}" '
            'role="img" stroke-linejoin="round" stroke-linecap="round">',
            f"<title>{escape(self.title)}</title><desc>{escape(self.description)}</desc>",
            "<defs>", *self.defs.values(), "</defs>", *self.parts, "</svg>"
        ]
        Path("docs/assets", name + ".svg").write_text("\n".join(content) + "\n", encoding="utf8", newline="\n")


def architecture():
    p = Plate(1000, "An assessment request", "Next.js signs in with Supabase. FastAPI checks the session, "
              "runs two local models and saves the visit before returning results. Weather and glossary routing are optional.", "#e8f6f2")
    p.label(44, 61, "An assessment request", 43, bold=True)
    p.label(45, 102, "Solid lines show the core path. Dashes mark optional requests.", 22, MUTED)
    p.lungs(1042, 17, .95)
    p.box(44, 144, 664, 132, WHITE, 22, "#b1d9ce")
    p.icon(72, 186, "screen")
    p.label(148, 199, "Browser  /  Next.js", 31, bold=True)
    p.label(148, 239, "Enter measurements or open a saved visit", 23, MUTED)
    p.arrow(708, 209, 79)
    p.arrow(104, 276, 78, down=True)
    p.label(129, 322, "Request + access token", 22, SEA)
    p.path("M641 354V315H953", SEA)
    p.path("M953 315V278m-6 10 6 -10 6 10", SEA)
    p.label(667, 304, "Verify token", 18, SEA)
    p.box(44, 354, 664, 436, INK, 25)
    p.icon(72, 382, "api", MINT)
    p.label(148, 415, "FastAPI", 34, WHITE, True)
    p.label(316, 414, "Validate session and inputs", 23, ICE)
    for y, kind, title, body in [
        (492, "features", "Feature preparation and XGBoost", "11 ordered features produce the model score"),
        (606, "tree", "Isolation Forest", "Four measurements produce a separate flag"),
        (720, "book", "Glossary request", "Match topic names to predefined entries"),
    ]:
        p.path(f"M72 {y-45}H680", "#34706d", 2)
        p.icon(72, y-15, kind, MINT)
        p.label(148, y, title, 27, WHITE, True, limit=535)
        p.label(148, y+35, body, 22, ICE, limit=535)
    for top, kind, title, a, b, optional in [
        (144, "lock", "Supabase Auth", "Sign in and issue", "a session token", False),
        (354, "db", "PostgreSQL", "Supabase saves visits", "under the owner ID", False),
        (522, "cloud", "OpenWeather", "Postal code lookup", "for local conditions", True),
        (668, "topic", "Gemini", "Select a topic from", "the glossary list", True),
    ]:
        p.box(788, top, 328, 132 if not optional else 122, PAPER if optional else WHITE, 20, "#e6d6af" if optional else "#b1d9ce")
        p.icon(805, top+38, kind, OCHRE if optional else SEA)
        p.label(868, top+39, title, 26, INK, True, limit=240)
        p.label(868, top+73, a, 21, MUTED, limit=242)
        p.label(868, top+102, b, 21, MUTED, limit=242)
        if kind == "cloud":
            p.path("M708 447H743V583", OCHRE, 3, dash=True)
            p.arrow(743, 583, 44, OCHRE, dashed=True)
        elif top != 144:
            p.arrow(708, top+61 if optional else top+66, 79, OCHRE if optional else SEA, dashed=optional)
    p.arrow(104, 790, 74, down=True)
    p.label(129, 835, "Return the assessment after the save succeeds", 22, SEA)
    p.box(44, 864, 1072, 100, "#b6ead9", 20)
    p.icon(72, 889, "chart")
    p.label(148, 924, "Next.js dashboard", 30, bold=True)
    p.label(448, 923, "Model score, outlier flags, history and local conditions", 23)
    p.save("architecture")




def pipeline():
    p = Plate(953, "Training, scoring and evaluation", "Synthetic training with SMOTE before the split. "
              "A saved XGBoost classifier scores eleven inputs. The outlier check is independent. "
              "Evaluation uses new simulations and the saved cutoff.", "#fff8ed")

    def section(y, number, title, light=False):
        p.dot(63, y-10, 25, MINT if light else INK)
        p.label(63, y-3, number, 19, INK if light else PAPER, True, True)
        p.label(105, y, title, 34, WHITE if light else INK, True)

    def caption(x, y, heading, note):
        p.label(x, y, heading, 26, INK, True, True, limit=350)
        p.label(x, y+36, note, 22, MUTED, center=True, limit=350)

    section(65, "01", "Training the classifier")
    # Illustrative class samples, partitioned sheets and a boosted tree.
    for row in range(4):
        for col in range(7):
            p.dot(131+col*23, 115+row*23, 8, "#cb7026" if (row+col*3) % 5 == 0 else JADE)
    p.arrow(327, 149, 114)
    for x, y, color in [(503, 115, "#b9decd"), (514, 105, "#77bda6"), (525, 95, INK)]:
        p.box(x, y, 130, 86, color, 10)
    p.box(626, 95, 29, 86, "#ec9e49", 8)
    for y in [114, 129, 144, 159]:
        p.path(f"M542 {y}h65", MINT, 4)
    p.arrow(718, 149, 114)
    p.path("M959 111V131M908 157V131H1010V157M908 157V173M883 193V173H933V193M1010 157V173M985 193V173H1035V193", SEA, 4)
    for x, y in [(959, 107), (908, 153), (1010, 153)]:
        p.dot(x, y, 14, INK)
        p.dot(x, y, 6, MINT)
    for x in [883, 933, 985, 1035]:
        p.dot(x, 193, 10, "#cb7026")
    caption(199, 241, "Synthetic cases", "Generate inputs and labels")
    caption(580, 241, "Balance, then split", "SMOTE before the 80/20 split")
    caption(959, 241, "Fit XGBoost", "Save the trees and cutoff")
    p.label(580, 324, "Related samples can fall on both sides of the split.", 22, OCHRE, center=True)

    # Independent branches start at the same visit. Neither feeds the other.
    p.box(18, 357, 1124, 355, INK, 26)
    section(422, "02", "Scoring a visit", True)
    p.lungs(164, 468, 1.12)
    p.label(164, 643, "Assessment", 26, WHITE, True, True)
    p.path("M252 535H284V487H321M284 535V614H321", MINT, 3)
    p.dot(284, 535, 6, MINT)
    for y in (487, 614):
        p.arrow(318, y, 34, MINT)
        p.arrow(680, y, 65, MINT)
    p.label(375, 485, "Derive 11 features", 27, WHITE, True)
    p.label(375, 519, "BMI, ratios, pollution = 50", 22, ICE)
    p.label(767, 485, "Saved XGBoost model", 27, WHITE, True)
    p.label(767, 519, "Positive at 0.42 or above", 22, ICE)
    p.path("M367 565H1095", "#367473", 2)
    p.label(375, 610, "4 outlier inputs", 27, WHITE, True)
    p.label(375, 645, "Age, FEV1, PEF and SpO2", 22, ICE)
    p.label(767, 610, "Isolation Forest", 27, WHITE, True)
    p.label(767, 645, "Independent outlier flag", 22, ICE)

    section(778, "03", "Evaluating the saved classifier")
    p.label(49, 864, "10,000", 54, SEA, True)
    p.label(50, 905, "Fresh simulations", 23, MUTED)
    p.arrow(291, 864, 76)
    p.label(406, 864, "0–99", 54, SEA, True)
    p.label(406, 905, "Pollution varies by case", 23, MUTED)
    p.arrow(692, 864, 76)
    p.icon(803, 817, "chart")
    p.label(872, 855, "Fixed cutoff", 28, bold=True)
    p.label(804, 905, "Errors and calibration", 23, MUTED)
    p.save("pipeline")
