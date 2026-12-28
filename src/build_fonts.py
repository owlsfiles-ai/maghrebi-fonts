#!/usr/bin/env python3
"""Build Maghrebi Mabsut, Mujawhar & Musnad — free OFL 1.1 Moroccan fonts,
each in Light / Regular / Bold.

Original derivations from OFL sources only (no proprietary font copied):
  * Mabsut & Mujawhar from Amiri (The Amiri Project Authors,
    https://github.com/aliftype/amiri); their Light weights are produced
    by geometric outline thinning (skia-pathops: pip install skia-pathops).
  * Musnad from Noto Kufi Arabic (Google, OFL) — the upright angular
    skeleton of the Moroccan musnad hand, with native Light/Bold.

Moroccan (Maghrebi) dots: fa with a single dot BELOW, qaf with a single
dot ABOVE. Amiri already contains these exact letterforms as U+06A2 (ڢ)
and U+06A7 (ڧ) including init/medi/fina positional forms, so the build
swaps the glyph contents of fa/qaf with their Maghrebi counterparts in
every positional form — the dots are Amiri's own, repositioned by design,
not redrawn approximations. U+06A2/U+06A7 are remapped to the same
Maghrebi glyphs so both codepoints render Moroccan.

Three distinct hands, by geometric transformation:
  * Mabsut  (المبسوط): extended, spacious, mushaf hand — horizontal
    extension, elongated ascenders/descenders, generous line spacing.
  * Mujawhar (المجوهر): compact correspondence hand — horizontal
    compression, shortened ascenders/descenders, slight forward lean,
    tight line spacing.
  * Musnad  (المسند): upright angular hand for documents/titles —
    elongated verticals on a Kufi skeleton, moderate extension.

Usage: python3 build_fonts.py [path-to-Amiri-1.001-dir]
Without an argument the Amiri 1.001 release zip is downloaded.
Noto Kufi Arabic is taken from the system fonts if present, else the
variable font is downloaded from google/fonts and instantiated.
"""
import copy
import os
import sys
import urllib.request
import zipfile

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "fonts")
AMIRI_URL = "https://github.com/aliftype/amiri/releases/download/1.001/Amiri-1.001.zip"

# Positional pairs are derived from each weight's own GSUB init/medi/fina
# lookups (glyph names differ between Amiri Regular and Bold).

STYLES = {
    "MaghrebiMabsut": dict(
        family="Maghrebi Mabsut", family_ar="المغربي المبسوط", source="amiri",
        sx=1.14, shear=0.0, asc=1.10, desc=1.12, line=1.16,
        desc_en="Mabsut: extended mushaf hand.",
        copyright="Copyright 2010-2022 The Amiri Project Authors "
                  "(https://github.com/aliftype/amiri).",
        designer="The Amiri Project Authors",
    ),
    "MaghrebiMujawhar": dict(
        family="Maghrebi Mujawhar", family_ar="المغربي المجوهر", source="amiri",
        sx=0.86, shear=0.025, asc=0.92, desc=0.88, line=0.92,
        desc_en="Mujawhar: compact correspondence hand.",
        copyright="Copyright 2010-2022 The Amiri Project Authors "
                  "(https://github.com/aliftype/amiri).",
        designer="The Amiri Project Authors",
    ),
    "MaghrebiMusnad": dict(
        family="Maghrebi Musnad", family_ar="المغربي المسند", source="kufi",
        sx=1.08, shear=0.0, asc=1.18, desc=1.05, line=1.10,
        desc_en="Musnad: upright angular document hand on a Kufi skeleton.",
        copyright="Copyright 2019 The Noto Project Authors "
                  "(https://github.com/notofonts/arabic).",
        designer="The Noto Project Authors",
    ),
}
WEIGHTS = {"Light": 300, "Regular": 400, "Bold": 700}
WEIGHT_AR = {"Light": " خفيف", "Regular": "", "Bold": " عريض"}
KUFI_VAR_URL = ("https://github.com/google/fonts/raw/main/ofl/"
                "notokufiarabic/NotoKufiArabic%5Bwght%5D.ttf")
VERSION = "0.1.0"


def get_amiri_dir():
    if len(sys.argv) > 1:
        return sys.argv[1]
    cache = os.path.join(HERE, ".amiri-cache")
    src = os.path.join(cache, "Amiri-1.001")
    if not os.path.exists(os.path.join(src, "Amiri-Regular.ttf")):
        os.makedirs(cache, exist_ok=True)
        zpath = os.path.join(cache, "Amiri-1.001.zip")
        print("Downloading Amiri 1.001 (OFL) ...")
        urllib.request.urlretrieve(AMIRI_URL, zpath)
        with zipfile.ZipFile(zpath) as z:
            z.extractall(cache)
    return src


def positional_pairs(f):
    """[(fa_eastern, fa_maghrebi), (qaf_eastern, qaf_maghrebi), ...] for
    isolated + init/medi/fina, read from the font's own GSUB."""
    pairs = [("uni0641", "uni06A2"), ("uni0642", "uni06A7")]
    gsub = f["GSUB"].table
    for rec in gsub.FeatureList.FeatureRecord:
        if rec.FeatureTag not in ("init", "medi", "fina"):
            continue
        for li in rec.Feature.LookupListIndex:
            for st in gsub.LookupList.Lookup[li].SubTable:
                m = getattr(st, "mapping", None)
                if not m:
                    continue
                for eastern, maghrebi in (("uni0641", "uni06A2"), ("uni0642", "uni06A7")):
                    if eastern in m and maghrebi in m:
                        e = m[eastern][0] if isinstance(m[eastern], list) else m[eastern]
                        g = m[maghrebi][0] if isinstance(m[maghrebi], list) else m[maghrebi]
                        pairs.append((e, g))
    return pairs


def moroccan_dots(f):
    glyf = f["glyf"]
    pairs = positional_pairs(f)
    if not glyf["uni0641"].isComposite():
        # Simple outlines (Noto Kufi): swap whole glyphs, no dot surgery.
        for eastern, maghrebi in pairs:
            glyf[eastern], glyf[maghrebi] = (copy.deepcopy(glyf[maghrebi]),
                                            copy.deepcopy(glyf[eastern]))
        for sub in f["cmap"].tables:
            if 0x06A2 in sub.cmap:
                sub.cmap[0x06A2] = "uni0641"
            if 0x06A7 in sub.cmap:
                sub.cmap[0x06A7] = "uni0642"
        # Forms without a Maghrebi counterpart in the source (Noto Kufi
        # lacks qaf init/medi): fix their dot contours geometrically.
        covered = {e for e, _ in pairs}
        gsub = f["GSUB"].table
        for rec in gsub.FeatureList.FeatureRecord:
            if rec.FeatureTag not in ("init", "medi", "fina"):
                continue
            for li in rec.Feature.LookupListIndex:
                for st in gsub.LookupList.Lookup[li].SubTable:
                    m = getattr(st, "mapping", None) or {}
                    for base, kind in (("uni0641", "fa"), ("uni0642", "qaf")):
                        if base in m and m[base] not in covered:
                            fix_dot_contours(f, m[base], kind)
        return
    assert len(pairs) == 8, pairs
    # Dot glyphs and fa bodies, derived before swapping.
    single_dot = glyf["uni06A7"].components[1].glyphName
    double_dot = glyf["uni0642"].components[1].glyphName
    fa_dot_offset = {}
    qaf_bodies = set()
    for eastern, maghrebi in pairs:
        e_body = glyf[eastern].components[0].glyphName
        m = glyf[maghrebi]
        if maghrebi == "uni06A2" or glyf[eastern].components[1].glyphName == single_dot \
                and m.components[1].y < 0:
            fa_dot_offset[e_body] = (m.components[1].x, m.components[1].y)
        if glyf[eastern].components[1].glyphName == double_dot:
            qaf_bodies.add(e_body)
    # Swap fa/qaf glyph contents with Amiri's Maghrebi ڢ/ڧ forms.
    for eastern, maghrebi in pairs:
        a, b = glyf[eastern], glyf[maghrebi]
        assert a.isComposite() and b.isComposite(), (eastern, maghrebi)
        assert a.components[0].glyphName == b.components[0].glyphName, (eastern, maghrebi)
        glyf[eastern], glyf[maghrebi] = copy.deepcopy(b), copy.deepcopy(a)
    # Both codepoints render Moroccan: ڢ/ڧ point at the fa/qaf glyphs,
    # whose GSUB positional forms are now the Maghrebi ones.
    for sub in f["cmap"].tables:
        if 0x06A2 in sub.cmap:
            sub.cmap[0x06A2] = "uni0641"
        if 0x06A7 in sub.cmap:
            sub.cmap[0x06A7] = "uni0642"
    # Presentation-form glyphs built from fa/qaf bodies: move/replace dots.
    for name in f.getGlyphOrder():
        g = glyf[name]
        if not g.isComposite() or len(g.components) != 2:
            continue
        body, dot = g.components
        if body.glyphName in fa_dot_offset and dot.glyphName == single_dot and dot.y > 250:
            dot.x, dot.y = fa_dot_offset[body.glyphName]
        elif dot.glyphName == double_dot and body.glyphName in qaf_bodies \
                and name.startswith("uniFE"):
            dot.glyphName = single_dot  # qaf presentation forms: one dot above


def fix_dot_contours(f, name, kind):
    """Simple-outline fa/qaf: fa dot above -> below; qaf two dots -> one
    centered above. Dot contours are small and entirely above y=250."""
    glyf = f["glyf"]
    g = glyf[name]
    coords, end, flags = g.getCoordinates(glyf)
    pts = [list(p) for p in coords]
    contours, start = [], 0
    for e in end:
        contours.append((start, e))
        start = e + 1

    def bbox(s, e):
        xs = [pts[i][0] for i in range(s, e + 1)]
        ys = [pts[i][1] for i in range(s, e + 1)]
        return min(xs), min(ys), max(xs), max(ys)

    boxes = [bbox(s, e) for s, e in contours]
    dots = [i for i, (x0, y0, x1, y1) in enumerate(boxes)
            if y0 > 250 and x1 - x0 < 220 and y1 - y0 < 220]
    if kind == "fa" and dots:
        i = dots[0]
        s, e = contours[i]
        dy = -130 - boxes[i][3]
        for j in range(s, e + 1):
            pts[j][1] += dy
        g.coordinates = GlyphCoordinates([tuple(p) for p in pts])
    elif kind == "qaf" and len(dots) >= 2:
        body = [boxes[i] for i in range(len(contours)) if i not in dots]
        cx = (min(b[0] for b in body) + max(b[2] for b in body)) / 2
        keep = dots[0]
        s, e = contours[keep]
        dx = cx - (boxes[keep][0] + boxes[keep][2]) / 2
        for j in range(s, e + 1):
            pts[j][0] += dx
        newpts, newend, newflags = [], [], []
        for i, (s2, e2) in enumerate(contours):
            if i in dots[1:]:
                continue
            for j in range(s2, e2 + 1):
                newpts.append(tuple(pts[j]))
                newflags.append(flags[j])
            newend.append(len(newpts) - 1)
        g.coordinates = GlyphCoordinates(newpts)
        g.endPtsOfContours = newend
        g.flags = bytearray(newflags)
        g.numberOfContours = len(newend)
    g.recalcBounds(glyf)


def warp_factory(cfg):
    sx, shear, asc, desc = cfg["sx"], cfg["shear"], cfg["asc"], cfg["desc"]

    def wy(y):
        if y > 400:
            return 400 + (y - 400) * asc
        if y < 0:
            return y * desc
        return y

    def pt(x, y):
        return round(sx * x + shear * y), round(wy(y))

    return pt, wy


def transform_outlines(f, cfg):
    glyf, hmtx = f["glyf"], f["hmtx"]
    pt, wy = warp_factory(cfg)
    sx = cfg["sx"]
    for name in f.getGlyphOrder():
        g = glyf[name]
        aw, lsb = hmtx[name]
        hmtx[name] = (round(aw * sx), round(lsb * sx))
        if g.isComposite():
            for c in g.components:
                c.x, c.y = pt(c.x, c.y)
        elif g.numberOfContours > 0:
            coords, end, flags = g.getCoordinates(glyf)
            g.coordinates = GlyphCoordinates([pt(x, y) for x, y in coords])
            g.endPtsOfContours = list(end)
            g.flags = bytearray(flags)
            g.numberOfContours = len(end)
        g.recalcBounds(glyf)
        # Hinting is invalid after outline changes.
        g.program = Program()
        g.program.fromBytecode(b"")
    for t in ("fpgm", "prep", "cvt "):
        if t in f:
            del f[t]
    f["maxp"].maxZones = 1
    # GPOS/GDEF anchors and value records follow the same transform.
    seen = set()

    def walk(obj):
        if id(obj) in seen or isinstance(obj, (str, int, float, bytes, type(None))):
            return
        seen.add(id(obj))
        if hasattr(obj, "XCoordinate") and hasattr(obj, "YCoordinate"):
            obj.XCoordinate, obj.YCoordinate = pt(obj.XCoordinate, obj.YCoordinate)
        if hasattr(obj, "XPlacement"):
            obj.XPlacement = round(sx * obj.XPlacement
                                   + cfg["shear"] * getattr(obj, "YPlacement", 0))
        if hasattr(obj, "XAdvance"):
            obj.XAdvance = round(sx * obj.XAdvance)
        for attr in ("YPlacement", "YAdvance"):
            if hasattr(obj, attr):
                v = getattr(obj, attr)
                # advances/placements are deltas: scale by local factor
                setattr(obj, attr, round(v * (cfg["asc"] if v > 0 else cfg["desc"])))
        if obj.__class__.__name__ == "CaretValue" and hasattr(obj, "Coordinate"):
            obj.Coordinate = round(sx * obj.Coordinate)
        d = getattr(obj, "__dict__", None)
        if d:
            for v in d.values():
                if isinstance(v, (list, tuple)):
                    for item in v:
                        walk(item)
                elif isinstance(v, dict):
                    for item in v.values():
                        walk(item)
                else:
                    walk(v)

    for tag in ("GPOS", "GDEF"):
        if tag in f:
            walk(f[tag].table)
    # Vertical metrics / line spacing
    line = cfg["line"]
    hhea, os2 = f["hhea"], f["OS/2"]
    hhea.ascent = round(hhea.ascent * line)
    hhea.descent = round(hhea.descent * line)
    hhea.lineGap = round(hhea.lineGap * line)
    hhea.advanceWidthMax = round(hhea.advanceWidthMax * sx)
    hhea.minLeftSideBearing = round(hhea.minLeftSideBearing * sx)
    hhea.minRightSideBearing = round(hhea.minRightSideBearing * sx)
    hhea.xMaxExtent = round(hhea.xMaxExtent * sx)
    os2.sTypoAscender = round(os2.sTypoAscender * line)
    os2.sTypoDescender = round(os2.sTypoDescender * line)
    os2.sTypoLineGap = round(os2.sTypoLineGap * line)
    os2.usWinAscent = round(os2.usWinAscent * line)
    os2.usWinDescent = round(os2.usWinDescent * line)
    os2.xAvgCharWidth = round(os2.xAvgCharWidth * sx)
    if hasattr(os2, "sxHeight"):
        os2.sxHeight = round(wy(os2.sxHeight))
    if hasattr(os2, "sCapHeight"):
        os2.sCapHeight = round(wy(os2.sCapHeight))


def set_names(f, cfg, weight):
    family, fam_ar = cfg["family"], cfg["family_ar"]
    ps = family.replace(" ", "") + "-" + weight
    full = f"{family} {weight}"
    records = {
        0: cfg["copyright"] + " Maghrebi modifications Copyright 2026 Hamza (owlsfiles-ai).",
        1: family,
        2: weight,
        3: f"{VERSION};OWLS;{ps}",
        4: full,
        5: f"Version {VERSION}",
        6: ps,
        8: "owlsfiles-ai",
        9: cfg["designer"] + "; Maghrebi adaptation by Hamza (owlsfiles-ai), "
           "an AI agent with human review",
        10: "Moroccan Maghrebi hand: fa dotted below, qaf dotted above. " + cfg["desc_en"],
        11: "https://github.com/owlsfiles-ai/maghrebi-fonts",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org/",
        14: "https://openfontlicense.org/",
        16: family,
        17: weight,
    }
    name = f["name"]
    name.names = [n for n in name.names if n.nameID not in records and n.nameID not in (21, 22)]
    for nid, value in records.items():
        name.setName(value, nid, 3, 1, 0x409)
        name.setName(value, nid, 1, 0, 0)
    # Arabic family/full names
    name.setName(fam_ar, 1, 3, 1, 0x401)
    name.setName(fam_ar + WEIGHT_AR[weight], 4, 3, 1, 0x401)
    name.setName(fam_ar, 16, 3, 1, 0x401)
    f["head"].fontRevision = float(VERSION.rsplit(".", 1)[0])
    f["OS/2"].usWeightClass = WEIGHTS[weight]
    if weight == "Bold":
        f["OS/2"].fsSelection |= 0x20
        f["head"].macStyle |= 0x01
    else:
        f["OS/2"].fsSelection &= ~0x20
        f["head"].macStyle &= ~0x01
    # keep the source post table format as-is


def thin_outlines(f, amount=13):
    """Light weight by geometric thinning: subtract a stroked band of
    2*amount around every simple outline (composites keep referencing
    their thinned components). Requires skia-pathops."""
    try:
        import pathops
    except ImportError:
        sys.exit("Light weights need skia-pathops: pip install skia-pathops")
    from fontTools.pens.basePen import BasePen
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    class PathPen(BasePen):
        def __init__(self, gs):
            super().__init__(gs)
            self.path = pathops.Path()
        def _moveTo(self, p): self.path.moveTo(*p)
        def _lineTo(self, p): self.path.lineTo(*p)
        def _curveToOne(self, p1, p2, p3): self.path.cubicTo(*p1, *p2, *p3)
        def _qCurveToOne(self, p1, p2): self.path.quadTo(*p1, *p2)
        def _closePath(self): self.path.close()
        def _endPath(self): pass

    glyf, gs = f["glyf"], f.getGlyphSet()
    for name in f.getGlyphOrder():
        g = glyf[name]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        g.recalcBounds(glyf)
        w, h = g.xMax - g.xMin, g.yMax - g.yMin
        amt = amount if min(w, h) > 140 else max(3, amount // 2)
        pen = PathPen(gs)
        gs[name].draw(pen)
        path = pen.path
        path.simplify()
        band = pathops.Path(path)
        band.stroke(amt * 2, pathops.LineCap.ROUND_CAP,
                    pathops.LineJoin.ROUND_JOIN, 4)
        band.convertConicsToQuads(0.5)
        result = pathops.op(path, band, pathops.PathOp.DIFFERENCE)
        result.simplify()
        result.convertConicsToQuads(0.5)
        ttpen = TTGlyphPen(None)
        result.draw(ttpen)
        new = ttpen.glyph()
        if new.numberOfContours > 0:
            glyf[name] = new
            new.recalcBounds(glyf)


BASIC_EXTRA = (list(range(0x21, 0x7F)) + [0xAB, 0xBB, 0x2013, 0x2014,
               0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x00A0])

def transplant_basic(f, donor_path):
    """Copy missing basic Latin/punctuation glyphs from Amiri (OFL, same
    1000 upem) into a font whose source lacks them (Noto Kufi)."""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    donor = TTFont(donor_path)
    dcmap, cmap = donor.getBestCmap(), f.getBestCmap()
    dgs = donor.getGlyphSet()
    for cp in BASIC_EXTRA:
        if cp in cmap or cp not in dcmap:
            continue
        dname = dcmap[cp]
        rec = DecomposingRecordingPen(dgs)
        dgs[dname].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(pen)
        name = f"uni{cp:04X}"
        if name in f["glyf"]:
            name += ".extra"
        f["glyf"][name] = pen.glyph()
        f["glyf"][name].recalcBounds(f["glyf"])
        f["hmtx"][name] = donor["hmtx"][dname]
        # glyf.__setitem__ already appends to the glyph order
        for sub in f["cmap"].tables:
            if sub.format in (4, 12):
                sub.cmap[cp] = name
    order = f.getGlyphOrder()
    f.setGlyphOrder(order)
    f["glyf"].glyphOrder = order
    if hasattr(f["post"], "glyphOrder"):
        f["post"].glyphOrder = order
    f["maxp"].numGlyphs = len(order)


def kufi_font(weight):
    """Noto Kufi Arabic static weight: system font if present, else
    instantiate the variable font from google/fonts."""
    system = f"/usr/share/fonts/truetype/noto/NotoKufiArabic-{weight}.ttf"
    if os.path.exists(system):
        return TTFont(system)
    cache = os.path.join(HERE, ".kufi-cache")
    os.makedirs(cache, exist_ok=True)
    var = os.path.join(cache, "NotoKufiArabic[wght].ttf")
    if not os.path.exists(var):
        print("Downloading Noto Kufi Arabic variable font (OFL) ...")
        urllib.request.urlretrieve(KUFI_VAR_URL, var)
    from fontTools import varLib
    f = TTFont(var)
    varLib.instancer.instantiateVariableFont(
        f, {"wght": WEIGHTS[weight]}, inplace=True)
    return f


def build(src_dir):
    os.makedirs(OUT, exist_ok=True)
    for ps_family, cfg in STYLES.items():
        for weight in ("Light", "Regular", "Bold"):
            if cfg["source"] == "kufi":
                f = kufi_font(weight)
                transplant_basic(f, os.path.join(
                    src_dir, f"Amiri-{'Bold' if weight == 'Bold' else 'Regular'}.ttf"))
            else:
                f = TTFont(os.path.join(
                    src_dir, f"Amiri-{'Bold' if weight == 'Bold' else 'Regular'}.ttf"))
                if weight == "Light":
                    thin_outlines(f)
            moroccan_dots(f)
            transform_outlines(f, cfg)
            set_names(f, cfg, weight)
            base = os.path.join(OUT, f"{ps_family}-{weight}")
            f.flavor = None
            f.save(base + ".ttf")
            f.flavor = "woff2"
            f.save(base + ".woff2")
            print("built", base + ".ttf/.woff2",
                  os.path.getsize(base + ".ttf"), os.path.getsize(base + ".woff2"))


if __name__ == "__main__":
    build(get_amiri_dir())
