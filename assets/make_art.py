"""Draws the README artwork: desk.svg, stack.svg, email.svg, linkedin.svg and one window per project.

Text is Anek Latin (Ek Type, SIL Open Font License), converted to outlines so it
looks the same everywhere. Usage: python make_art.py FONT_DIR OUTPUT_DIR
FONT_DIR holds title.ttf, name.ttf, text.ttf and book.ttf, cut from the variable font.
"""
import random
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = sys.argv[1], sys.argv[2]

INK, NIGHT, PLUM, DUSK = "#15132f", "#1f1b45", "#2d2559", "#57386f"
GLOW, LAMP, CHAI, MINT = "#f08a5d", "#ffcf73", "#c8743a", "#84e0cb"
PAPER, SKY, ROOF = "#fbefdc", "#a9b6ff", "#4a3d80"


class Face:
    def __init__(self, name):
        path = f"{FONTS}/{name}.ttf"
        self.tt = TTFont(path)
        self.glyphs, self.order = self.tt.getGlyphSet(), self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))

    def path(self, text, x, y, size, fill, anchor="start"):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        k = size / self.upm
        width = sum(p.x_advance for p in buf.glyph_positions) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
            x += pos.x_advance * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


TITLE, NAME, TEXT, BOOK = Face("title"), Face("name"), Face("text"), Face("book")


def rect(x, y, w, h, fill, r=0, extra=""):
    rx = f' rx="{r}"' if r else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"{rx} fill="{fill}" {extra}/>'


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" {extra}/>'


def poly(points, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}" {extra}/>'


def stroke(d, colour, width, extra=""):
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def save(name, w, h, title, css, defs, body, radius=22):
    css += "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    open(f"{OUT}/{name}.svg", "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">\n'
        f'<title id="t">{title}</title>\n<style>{css}</style>\n'
        f'<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>{defs}</defs>\n'
        f'<g clip-path="url(#frame)">\n' + "\n".join(body) + "\n</g>\n</svg>\n")


LETTERS = {
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
}


def desk():
    rnd = random.Random(7)
    W, H, SILL = 1000, 520, 384
    b = [rect(0, 0, W, SILL, "url(#sky)")]
    for _ in range(34):
        b.append(circle(rnd.uniform(10, 990), rnd.uniform(8, 110), rnd.choice((0.9, 1.2, 1.7)), PAPER, f'opacity="{rnd.uniform(.35, .9):.2f}"'))
    b += [circle(590, 62, 46, PAPER, 'opacity=".07"'), circle(590, 62, 27, PAPER), circle(581, 55, 5, "#e6d3bd"), circle(599, 70, 7, "#e6d3bd")]
    # far skyline
    x = -10
    while x < W:
        w, h = rnd.uniform(26, 60), rnd.uniform(60, 150)
        b.append(rect(x, SILL - h, w, h, "#6a4272" if rnd.random() < .5 else "#5c3b70"))
        x += w - 1
    # five apartment blocks, lit windows spell the name
    for n, (letter, cx, top) in enumerate(zip("SALAJ", (140, 320, 500, 680, 860), (92, 70, 98, 80, 90))):
        w, cw, ch, gx, gy = 132, 15, 15, 7, 8
        left = cx - w / 2
        b.append(rect(left, top, w, SILL - top, NIGHT))
        b.append(rect(left, top, 5, SILL - top, PLUM))
        b.append(rect(left - 4, top - 6, w + 8, 7, PLUM))
        if n in (0, 3):  # rooftop water tank
            tx = cx + (24 if n == 0 else -34)
            b += [rect(tx - 14, top - 32, 28, 22, ROOF, 4), rect(tx - 9, top - 37, 18, 6, ROOF, 2), rect(tx - 12, top - 11, 3, 6, ROOF), rect(tx + 9, top - 11, 3, 6, ROOF)]
        elif n in (1, 4):  # aerial
            b.append(stroke(f"M{cx + 30} {top - 6}v-26M{cx + 20} {top - 28}h20M{cx + 23} {top - 21}h14", ROOF, 2.5))
        else:  # dish
            b.append(stroke(f"M{cx - 34} {top - 6}v-12", ROOF, 3) + f'<ellipse cx="{cx - 34}" cy="{top - 22}" rx="12" ry="7" fill="{ROOF}" transform="rotate(-32 {cx - 34} {top - 22})"/>')
        x0 = cx - (5 * cw + 4 * gx) / 2
        for r in range(12):
            y = top + 18 + r * (ch + gy)
            if y + ch > SILL:
                break
            for c in range(5):
                wx = x0 + c * (cw + gx)
                b.append(rect(wx, y, cw, ch, "#2b2557", 1.5))
                if r < 7 and LETTERS[letter][r][c] == "1":
                    d = 350 + n * 190 + rnd.uniform(0, 620)
                    b.append(rect(wx, y, cw, ch, rnd.choice((LAMP, LAMP, "#ffdc93", "#ffc35c")), 1.5, f'class="on" style="animation-delay:{d:.0f}ms"'))
    # window frame
    b += [rect(226, 0, 8, SILL, INK), rect(766, 0, 8, SILL, INK), rect(0, SILL - 2, W, 14, "#4a3164"), rect(0, SILL - 2, W, 3, "#6d4a83")]
    # desk
    b += [rect(0, SILL + 12, W, H - SILL - 12, "url(#wood)"), rect(0, SILL + 12, W, 3, "#8f5560")]
    b.append('<ellipse cx="500" cy="478" rx="250" ry="34" fill="url(#screenglow)"/>')
    # lamp
    b.append('<polygon points="118,330 178,322 330,478 60,478" fill="url(#beam)"/><ellipse cx="196" cy="478" rx="150" ry="20" fill="#ffcf73" opacity=".2"/>')
    b += ['<ellipse cx="62" cy="474" rx="36" ry="8" fill="#0f0d26"/>', stroke("M62 470L44 388L112 306", PAPER, 6), circle(44, 388, 6, GLOW)]
    b.append('<g transform="rotate(-8 140 312)"><path d="M112 326Q112 292 144 290Q176 292 176 326Z" fill="#f08a5d"/><rect x="108" y="323" width="72" height="7" rx="3.5" fill="#fbefdc"/></g>')
    # cutting chai
    b.append('<ellipse cx="290" cy="484" rx="34" ry="6" fill="#15132f" opacity=".45"/>')
    b += [poly([(262, 418), (318, 418), (311, 482), (269, 482)], CHAI), poly([(262, 418), (318, 418), (317, 428), (263, 428)], "#e6a468")]
    b += [stroke("M259 406L268 484H312L321 406", PAPER, 3, 'opacity=".85"'), stroke("M276 432L279 478M290 432V478M304 432L301 478", PAPER, 2, 'opacity=".35"'), '<ellipse cx="290" cy="406" rx="31" ry="4" fill="none" stroke="#fbefdc" stroke-width="2.5" opacity=".85"/>']
    for i, sx in enumerate((276, 291, 305)):
        b.append(stroke(f"M{sx} 398q-9 -11 0 -22t0 -22", PAPER, 3, f'class="steam" opacity=".5" style="animation-delay:{-i * 1.3:.1f}s"'))
    # laptop
    b += [rect(394, 314, 212, 142, INK, 10), rect(402, 322, 196, 126, "#171a3d", 4)]
    css_lines, lines = "", [
        [(0, 44, GLOW), (50, 66, PAPER)], [(14, 30, SKY), (50, 58, MINT)], [(14, 52, PAPER), (72, 30, LAMP)],
        [(28, 74, MINT)], [(28, 38, GLOW), (72, 52, PAPER)], [(14, 24, SKY)], [(0, 58, LAMP), (64, 34, MINT)]]
    screen = []
    for i, segs in enumerate(lines):
        y, end = 335 + i * 15, max(s + w for s, w, _ in segs)
        screen += [rect(414 + s, y, w, 6, c, 3) for s, w, c in segs]
        t0, t1 = 4 + i * 9, 4 + i * 9 + 7
        css_lines += f"@keyframes l{i}{{0%,{t0}%{{transform:translateX(0)}}{t1}%,97%{{transform:translateX(190px)}}98%,100%{{transform:translateX(0)}}}}"
        screen.append(rect(410, y - 3, 182, 12, "#171a3d", 0, f'style="transform:translateX(190px);animation:l{i} 14s steps({max(4, end // 9)}) infinite"'))
    b.append('<g clip-path="url(#screen)">' + "".join(screen) + "</g>")
    b += [poly([(388, 456), (612, 456), (646, 484), (354, 484)], "#3b3470"), rect(354, 483, 292, 6, "#241f4d", 3), poly([(404, 461), (596, 461), (610, 472), (390, 472)], "#241f4d"), poly([(470, 475), (530, 475), (533, 481), (467, 481)], "#4c448a")]
    # game controller
    b.append('<ellipse cx="722" cy="488" rx="62" ry="6" fill="#15132f" opacity=".45"/>')
    b.append(f'<path d="M682 432Q722 422 762 432Q780 438 786 470Q788 490 772 488Q762 486 752 470Q722 464 692 470Q682 486 672 488Q656 490 658 470Q664 438 682 432Z" fill="{MINT}"/>')
    b += [rect(684, 445, 20, 6, INK, 2), rect(691, 438, 6, 20, INK, 2), circle(752, 441, 4, GLOW), circle(761, 449, 4, LAMP), circle(743, 449, 4, SKY), circle(752, 457, 4, PAPER), rect(716, 442, 12, 5, INK, 2.5)]
    # music player
    b.append('<ellipse cx="826" cy="488" rx="32" ry="5" fill="#15132f" opacity=".45"/>')
    b.append('<g transform="rotate(-6 826 450)">' + rect(804, 408, 44, 78, INK, 8) + rect(808, 414, 36, 66, "#3b3470", 4)
             + "".join(rect(812 + i * 7.4, 438, 5, 34, c, 2, f'class="eq" style="animation-delay:{-i * .37:.2f}s;animation-duration:{.9 + i * .13:.2f}s"') for i, c in enumerate((GLOW, LAMP, MINT, SKY))) + circle(826, 426, 5, PAPER) + "</g>")
    # headphones on a stand
    b += ['<ellipse cx="918" cy="486" rx="36" ry="6" fill="#0f0d26"/>', rect(915, 384, 6, 102, "#0f0d26", 3)]
    b += [stroke("M882 442V424Q882 380 918 380Q954 380 954 424V442", PAPER, 8), rect(870, 428, 22, 40, GLOW, 9), rect(944, 428, 22, 40, GLOW, 9), rect(886, 432, 8, 32, INK, 4), rect(942, 432, 8, 32, INK, 4)]
    css = (".on{animation:on 420ms ease-out backwards}@keyframes on{0%{opacity:0}35%{opacity:1}55%{opacity:.3}100%{opacity:1}}"
           ".steam{animation:steam 4s linear infinite}@keyframes steam{0%{transform:translateY(8px);opacity:0}35%{opacity:.55}100%{transform:translateY(-16px);opacity:0}}"
           ".eq{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(.7);animation:eq 1s ease-in-out infinite alternate}@keyframes eq{0%{transform:scaleY(.25)}40%{transform:scaleY(.85)}70%{transform:scaleY(.45)}100%{transform:scaleY(1)}}" + css_lines)
    defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".45" stop-color="#3a2c69"/><stop offset=".8" stop-color="#a14f6e"/><stop offset="1" stop-color="{GLOW}"/></linearGradient>'
            '<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b3d50"/><stop offset="1" stop-color="#3d2443"/></linearGradient>'
            f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LAMP}" stop-opacity=".5"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="screenglow"><stop offset="0" stop-color="{MINT}" stop-opacity=".45"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient>'
            '<clipPath id="screen"><rect x="402" y="322" width="196" height="126" rx="4"/></clipPath>')
    save("desk", W, H, "A desk at night in Indore. In the city outside, lit apartment windows spell SALAJ.", css, defs, b)


def window(name, title, line, light, drape, css, scene):
    """One lit window in a night-time wall. The scene is drawn in a 400 x 200 box."""
    W, H = 480, 346
    b = [rect(0, 0, W, H, NIGHT)]
    defs = f'<radialGradient id="halo"><stop offset="0" stop-color="{light}" stop-opacity=".38"/><stop offset=".55" stop-color="{light}" stop-opacity=".16"/><stop offset="1" stop-color="{light}" stop-opacity="0"/></radialGradient>'
    b += ['<ellipse cx="240" cy="130" rx="330" ry="200" fill="url(#halo)"/>',
          rect(28, 18, 424, 224, INK, 8), rect(40, 30, 400, 200, light, 3),
          f'<svg x="40" y="30" width="400" height="200" viewBox="0 0 400 200">{"".join(scene)}</svg>']
    for flip in ("", ' transform="matrix(-1 0 0 1 480 0)"'):
        b.append(f'<g{flip}><path d="M40 30H92Q90 104 58 136Q66 186 72 230H40Z" fill="{drape}"/><path d="M54 30Q56 96 47 134M72 30Q72 92 54 132M50 144Q52 190 50 230M60 146Q63 190 62 230" fill="none" stroke="{INK}" stroke-width="2" opacity=".22"/><rect x="38" y="131" width="24" height="8" rx="4" fill="{PAPER}"/></g>')
    b += [rect(36, 24, 408, 7, "#4a3f86", 3), rect(18, 238, 444, 13, "#4a3f86", 3), rect(18, 238, 444, 3, "#6a5db0", 2)]
    b += [NAME.path(title, 28, 292, 35, PAPER), TEXT.path(line, 28, 324, 26, "#c3bbe4")]
    save(name, W, H, f"{title}: {line}", css, defs, b, 18)


def lexshift():
    s = [rect(98, 22, 204, 190, "#e9a94f", 4, 'opacity=".5"'), rect(90, 14, 204, 190, PAPER, 4)]
    s += [rect(110, 34, 96, 9, INK, 4), rect(110, 54, 164, 6, "#d8c6ab", 3), rect(110, 68, 150, 6, "#d8c6ab", 3), rect(110, 82, 120, 6, "#d8c6ab", 3), rect(110, 172, 164, 6, "#d8c6ab", 3), rect(110, 186, 110, 6, "#d8c6ab", 3)]
    s.append('<g class="old">' + TITLE.path("IPC", 192, 153, 60, "#b9a78c", "middle") + stroke("M138 134H246", GLOW, 6) + "</g>")
    s.append('<g class="new">' + rect(120, 100, 144, 62, "none", 8, f'stroke="#c2452f" stroke-width="5" transform="rotate(-5 192 131)"') + '<g transform="rotate(-5 192 131)">' + TITLE.path("BNS", 192, 152, 58, "#c2452f", "middle") + "</g></g>")
    css = (".old{opacity:0;animation:old 7s infinite}.new{transform-box:fill-box;transform-origin:center;animation:new 7s infinite}"
           "@keyframes old{0%,30%{opacity:1}34%,94%{opacity:0}100%{opacity:1}}"
           "@keyframes new{0%,32%{opacity:0;transform:scale(1.25);animation-timing-function:cubic-bezier(.23,1,.32,1)}37%,92%{opacity:1;transform:scale(1)}96%,100%{opacity:0;transform:scale(1)}}")
    window("lexshift", "LexShift", "Updates old legal papers", LAMP, "#e2953f", css, s)


def iterix():
    dark, ease = "#1d5a58", "animation-timing-function:cubic-bezier(.77,0,.175,1)"
    s = []
    for x, head, notes in ((70, GLOW, ((44, LAMP), (134, PAPER))), (160, LAMP, ((44, PAPER),)), (250, "#4f9d69", ((44, SKY),))):
        s += [rect(x, 12, 80, 180, dark, 8), rect(x + 10, 24, 34, 8, head, 4)]
        for y, c in notes:
            s += [rect(x + 8, y, 64, 38, c, 5), rect(x + 16, y + 11, 42, 5, INK, 2.5, 'opacity=".55"'), rect(x + 16, y + 22, 28, 5, INK, 2.5, 'opacity=".3"')]
    # one task is dragged from the first column to the last, then ticked off
    s.append('<g class="task">' + rect(258, 89, 64, 38, PAPER, 5, 'stroke="#c2452f" stroke-width="3"') + rect(266, 100, 30, 5, INK, 2.5, 'opacity=".55"') + rect(266, 111, 22, 5, INK, 2.5, 'opacity=".3"')
             + '<g class="tick">' + circle(309, 108, 9, "#4f9d69") + stroke("M304.500 108.500L308 112L314 104.500", PAPER, 3) + "</g></g>")
    css = (f".task{{animation:task 8s infinite}}@keyframes task{{0%,14%{{transform:translate(-180px,0);{ease}}}26%,40%{{transform:translate(-90px,0);{ease}}}52%,94%{{transform:none;opacity:1}}97%{{transform:none;opacity:0}}98%{{transform:translate(-180px,0);opacity:0}}100%{{transform:translate(-180px,0);opacity:1}}}}"
           ".tick{transform-box:fill-box;transform-origin:center;animation:tick 8s infinite}@keyframes tick{0%,54%{opacity:0;transform:scale(.6);animation-timing-function:cubic-bezier(.23,1,.32,1)}59%,98%{opacity:1;transform:none}99%,100%{opacity:0;transform:scale(.6)}}")
    window("iterix", "Iterix", "Team boards from my internship", MINT, "#3fa896", css, s)


def interleet():
    skin, line = "#8a3b3f", "#5b2334"
    s = [circle(200, 236, 78, line), f'<path d="M160 78Q160 38 200 38Q240 38 240 78V104Q240 146 200 146Q160 146 160 104Z" fill="{skin}"/>', f'<path d="M154 88Q148 26 200 26Q252 26 246 88Q240 62 222 56Q190 66 164 58Q156 70 154 88Z" fill="{line}"/>',
         circle(184, 92, 5, PAPER), circle(216, 92, 5, PAPER), stroke("M186 120Q200 130 214 120", PAPER, 4)]
    s.append(stroke("M118 48V20H146M254 20H282V48M282 138V166H254M146 166H118V138", PAPER, 7))
    s.append('<g class="scan">' + rect(112, 20, 176, 5, PAPER, 2.5) + rect(118, 25, 164, 16, PAPER, 0, 'opacity=".22"') + "</g>")
    s += [rect(292, 62, 56, 32, PAPER, 10), poly([(300, 86), (292, 106), (316, 92)], PAPER), rect(301, 72, 38, 5, line, 2.5), rect(301, 81, 24, 5, line, 2.5)]
    s += [rect(44, 92, 60, 32, line, 10), poly([(96, 116), (106, 136), (80, 122)], line), rect(54, 102, 40, 5, PAPER, 2.5), rect(54, 111, 26, 5, PAPER, 2.5)]
    css = ".scan{transform:translateY(70px);animation:scan 3.6s ease-in-out infinite alternate}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(122px)}}"
    window("interleet", "InterLeet", "Practise for tech interviews", "#f6a58d", "#cf6a5c", css, s)


def club():
    s, css = [], ".up{transform-box:fill-box;transform-origin:50% 100%}"
    for i, (x, h, n, c) in enumerate(((78, 84, "2", "#5a63c4"), (158, 122, "1", "#343c94"), (238, 58, "3", "#7680dd"))):
        t = (14, 24, 4)[i]
        css += f".u{i}{{animation:u{i} 9s infinite}}@keyframes u{i}{{0%,{t}%{{transform:scaleY(0);animation-timing-function:cubic-bezier(.23,1,.32,1)}}{t + 9}%,95%{{transform:scaleY(1)}}100%{{transform:scaleY(0)}}}}"
        s.append(f'<g class="up u{i}">{rect(x, 200 - h, 80, h + 2, c)}{TITLE.path(n, x + 40, 200 - h + 46, 40, PAPER, "middle")}</g>')
    css += ".cup{animation:cup 9s infinite}@keyframes cup{0%,33%{opacity:0;transform:translateY(-14px);animation-timing-function:cubic-bezier(.23,1,.32,1)}39%,95%{opacity:1;transform:none}100%{opacity:0;transform:none}}"
    s.append('<g class="cup">' + stroke("M178 34H166Q166 54 184 54M218 34H230Q230 54 212 54", "#a3571f", 5) + '<path d="M176 24H220V38Q220 60 198 60Q176 60 176 38Z" fill="#ffcf73"/>' + rect(194, 58, 8, 10, "#ffcf73") + rect(182, 67, 32, 8, "#a3571f", 2) + "</g>")
    window("club", "Chaos Computer Club India", "Contests for our campus club", SKY, "#6d78d6", css, s)


def stack():
    W, H = 1000, 262
    b = [rect(0, 0, W, H, NIGHT), '<ellipse cx="500" cy="120" rx="640" ry="230" fill="url(#halo)"/>']
    piles = [
        [("MongoDB", 236, 6, "#4f9d69", PAPER), ("Express", 262, -8, PAPER, INK), ("React", 246, 10, "#6fc7e8", INK), ("Node.js", 280, 0, "#8cc152", INK)],
        [("LangChain", 244, 8, MINT, INK), ("Gemini", 226, -10, SKY, INK), ("FastAPI", 262, 4, "#1f9c8c", PAPER), ("Python", 284, 0, LAMP, INK)],
        [("TypeScript", 238, -6, "#4a73c9", PAPER), ("Redis", 220, 12, "#d8513d", PAPER), ("AWS S3", 256, -4, GLOW, INK), ("Docker", 282, 0, "#3f8fe0", INK)]]
    for cx, pile in zip((178, 500, 822), piles):
        b.append(f'<ellipse cx="{cx}" cy="226" rx="156" ry="7" fill="{INK}" opacity=".6"/>')
        for i, (name, w, dx, c, ink) in enumerate(pile):
            y, x = 224 - (4 - i) * 47, cx - w / 2 + dx
            b += [rect(x, y, w, 46, c, 5), rect(x + 14, y, 6, 46, ink, 0, 'opacity=".28"'), rect(x + w - 20, y, 6, 46, ink, 0, 'opacity=".28"'), rect(x, y + 41, w, 5, INK, 3, 'opacity=".16"'), BOOK.path(name, x + w / 2, y + 35, 35, ink, "middle")]
    b += [rect(0, 224, W, 14, "#8a5560"), rect(0, 224, W, 3, "#b57a7c"), rect(0, 238, W, 24, INK, 0, 'opacity=".35"')]
    save("stack", W, H, "Books stacked on a shelf: MongoDB, Express, React, Node.js, LangChain, Gemini, FastAPI, Python, TypeScript, Redis, AWS S3 and Docker", "",
         f'<radialGradient id="halo"><stop offset="0" stop-color="{LAMP}" stop-opacity=".22"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>', b)


def contact(name, title, line, css, scene):
    """Something on the desk to click. The object sits left of x = 170."""
    W, H = 480, 190
    defs = ('<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b3d50"/><stop offset="1" stop-color="#3d2443"/></linearGradient>'
            f'<radialGradient id="pool"><stop offset="0" stop-color="{LAMP}" stop-opacity=".3"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>')
    b = [rect(0, 0, W, H, "url(#wood)"), '<ellipse cx="104" cy="98" rx="190" ry="120" fill="url(#pool)"/>'] + scene
    b += [NAME.path(title, 196, 94, 35, PAPER), TEXT.path(line, 196, 128, 26, "#e3cfd6")]
    save(name, W, H, f"{title}: {line}", css, defs, b, 18)


def email():
    s = ['<ellipse cx="104" cy="166" rx="74" ry="7" fill="#15132f" opacity=".35"/>', poly([(36, 84), (104, 34), (172, 84)], "#c98a3c")]
    s.append('<g class="letter">' + rect(50, 34, 108, 100, PAPER, 4) + rect(64, 48, 46, 7, GLOW, 3.5) + rect(64, 63, 80, 5, "#d8c6ab", 2.5) + rect(64, 75, 66, 5, "#d8c6ab", 2.5) + "</g>")
    s += [f'<path d="M36 84L104 132L172 84V156Q172 164 164 164H44Q36 164 36 156Z" fill="{LAMP}"/>', stroke("M40 161L88 121M168 161L120 121", "#e2a54c", 3), circle(104, 134, 12, GLOW)]
    css = ".letter{animation:letter 7s infinite}@keyframes letter{0%,8%{transform:translateY(30px);animation-timing-function:cubic-bezier(.23,1,.32,1)}18%,92%{transform:none;animation-timing-function:cubic-bezier(.77,0,.175,1)}100%{transform:translateY(30px)}}"
    contact("email", "Email me", "salaj9877@gmail.com", css, s)


def linkedin():
    blue = "#3f8fe0"
    s = ['<ellipse cx="104" cy="174" rx="54" ry="6" fill="#15132f" opacity=".35"/>', '<g transform="rotate(-5 104 96)">', rect(62, 18, 84, 154, INK, 13), rect(68, 25, 72, 140, "#3b3470", 8), rect(93, 30, 22, 4, INK, 2)]
    s += [rect(81, 48, 46, 46, blue, 9), NAME.path("in", 104, 83, 36, PAPER, "middle"), rect(80, 108, 48, 6, PAPER, 3), rect(86, 121, 36, 5, "#a79fd6", 2.5), rect(80, 138, 48, 14, blue, 7), "</g>"]
    s.append('<g class="ping">' + rect(126, 22, 44, 28, MINT, 9) + poly([(134, 46), (130, 60), (148, 48)], MINT) + "".join(circle(x, 36, 3, INK) for x in (138, 148, 158)) + "</g>")
    css = ".ping{transform-box:fill-box;transform-origin:10% 100%;animation:ping 7s infinite}@keyframes ping{0%,24%{opacity:0;transform:scale(.9);animation-timing-function:cubic-bezier(.23,1,.32,1)}29%,94%{opacity:1;transform:none}100%{opacity:0;transform:none}}"
    contact("linkedin", "LinkedIn", "Salaj Anjane", css, s)


for draw in (desk, lexshift, iterix, interleet, club, stack, email, linkedin):
    draw()
