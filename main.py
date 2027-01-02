import os

from picosvg.svg import SVG
from picosvg.svg_types import SVGPath as picoSVGPath
import picosvg.svg_pathops as pathops

from fontTools.fontBuilder import FontBuilder
from fontTools.svgLib.path import SVGPath as ftSVGPath
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

from fontTools.feaLib.builder import addOpenTypeFeatures
from fontTools.ttLib import TTFont

import glyphs_codepoints
import glyphs_additionals
from create_lig import create_ligatures
from font_preview import main as create_preview

font_name = "nasin-linja"
version = "3.1"

EM      = 1150
WIDTH   = 1150
ASCENT  = 1425
DESCENT = -500

UL_POS =  -575
UL_THICK = 150

COPYRIGHT = "Copyright (c) 2026-2027 Naurim (https://github.com/Naurim)"
LICENSE   = "Licensed under the SIL Open Font License, Version 1.1. https://openfontlicense.org"
URL       = "https://openfontlicense.org"

glyphs = {}
metrics = {}

cmap = {0x20: "space", 0x200B: "spaceTok", 0x3000: "fullSpaceTok"} | glyphs_codepoints.ASCII | {codepoint: f"{name}Tok" for codepoint, name in glyphs_codepoints.sp_total.items()}
required_glyphs = [".notdef", ".null"]
glyphs_order = required_glyphs + list(cmap.values()) + glyphs_additionals.ASCII + [
    f"{glyph}Tok" for glyph in glyphs_additionals.sp_total
] + [
    f"{glyph}OutTok" for glyph in glyphs_additionals.sp_outer
] + [
    f"{glyph}InTok" for glyph in glyphs_additionals.sp_scaled
] + [
    f"{glyph}StcTok" for glyph in glyphs_additionals.sp_scaled
] + [".mark"]

COMBINING = [
    f"{glyph}Tok" for glyph in
    ["combCart", "combPiExt", "combExt"]
    + glyphs_additionals.sp_ext_extra
    + [f"cartTally{i}" for i in range(1, 6)]
]

fb = FontBuilder(EM, isTTF=False)

fb.setupGlyphOrder(glyphs_order)
fb.setupCharacterMap(cmap)

specialGlyphs = {
    ".null": 0,
    "spaceTok": 0,
    "space": WIDTH / 2,
    "fullSpaceTok": WIDTH,
    ".mark": 0
} | {
    f"{name}Tok": 0 for name in glyphs_codepoints.sp_control.values()
} | {
    f"{name}Tok": 0 for name in glyphs_additionals.sp_control
}
for special_glyph, width in specialGlyphs.items():
    pen = T2CharStringPen(width, None)
    glyphs[special_glyph] = pen.getCharString()
    metrics[special_glyph] = (width, 0)


def merge_svg_paths(svg):
    paths = list(svg.shapes())
    vb = svg.view_box()

    merged = list(pathops.union(
        [p.as_cmd_seq() for p in paths],
        ["nonzero"] * len(paths)
    ))

    merged_path = picoSVGPath().from_commands(merged)

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
                    viewBox="0 0 {vb.w} {vb.h}">
                   <path d="{merged_path.d}"/>
               </svg>'''


def proc_svg(glyphs_, *, dy=0, combining=False, zeroWidth=False):
    for glyph, path in glyphs_:
        svg = SVG.parse(path).topicosvg(inplace=True)
        vb = svg.view_box()

        comb  = combining or glyph in COMBINING
        width = 0 if comb or zeroWidth else vb.w
        dx    = -vb.w if comb else 0

        ft_svg = ftSVGPath.fromstring(merge_svg_paths(svg))

        t2_pen = T2CharStringPen(width, None)
        pen = TransformPen(t2_pen, (1, 0, 0, -1, dx, ASCENT + dy))
        ft_svg.draw(pen)

        glyphs[glyph] = t2_pen.getCharString()
        metrics[glyph] = (width, 0)

def sources(names, folder, suffix=""):
    return [(f"{n}{suffix}", f"glyphs/{folder}/{n}.svg") for n in names]


proc_svg(
    sources([*glyphs_codepoints.ASCII.values(), *glyphs_additionals.ASCII], "ASCII")
    + sources([*glyphs_codepoints.sp_rendered.values(), *glyphs_additionals.sp_rendered], "tokipona", "Tok")
    + sources(glyphs_additionals.sp_outer, "outer", "OutTok")
    + [(".notdef", "glyphs/.notdef.svg")]
)
proc_svg(
    sources(glyphs_additionals.sp_scaled, "inner", "InTok")
    + sources(glyphs_additionals.sp_scaled, "stacked", "StcTok")
    , zeroWidth=True
)

fb.setupCFF(
    psName         = f"{font_name}",
    fontInfo       = {"UnderlinePosition": UL_POS, "UnderlineThickness": UL_THICK},
    charStringsDict= glyphs,
    privateDict    = {},
)
fb.setupNameTable({
    "familyName":    {"en": f"{font_name}"},
    "styleName":     {"en": "Regular"},
    "uniqueFontIdentifier": f"{font_name}-Regular",
    "fullName":             f"{font_name} Regular",
    "psName":               f"{font_name}-Regular",

    "copyright":          COPYRIGHT,
    "licenseDescription": LICENSE,
    "licenseInfoURL":     URL,

    "version": f"Version {version}",
})

fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(
    ascent  = ASCENT,
    descent = DESCENT,
    lineGap = 0,
)
fb.setupOS2(
    sTypoAscender  = ASCENT,
    sTypoDescender = DESCENT,
    sTypoLineGap   = 0,
    usWinAscent    = ASCENT,
    usWinDescent   = abs(DESCENT),
    fsSelection    = 0x40,
    fsType         = 0,
)
# fb.font["OS/2"].fsSelection |= (1 << 7)
fb.setupPost(
    underlinePosition  = UL_POS,
    underlineThickness = UL_THICK,
)

fb.save(f"{font_name}.otf")

create_ligatures()

font = TTFont(f"{font_name}.otf")
addOpenTypeFeatures(font, "ligatures.fea")
font.save(f"{font_name}.otf")

font = TTFont(f"{font_name}.otf")
create_preview()