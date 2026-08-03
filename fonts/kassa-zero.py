# собирает kassa zero: берёт букву O из handjet и ставит её на место нуля.
# у handjet ноль с точкой внутри, в кегле 22-24 он слипается и читается как 8 (2026 -> 2826).
# ширина у O и нуля одинаковая, так что строки не прыгают.
#
#   pip install fonttools brotli
#   python kassa-zero.py handjet-latin-500.woff2 500 kassa-zero-500.woff2
#   python kassa-zero.py handjet-latin-700.woff2 700 kassa-zero-700.woff2
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

src, weight, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
style = {500: 'Medium', 700: 'Bold'}[weight]

font = TTFont(src)
assert font['hmtx']['zero'] == font['hmtx']['O'], 'у нуля и O разная ширина'

for table in font['cmap'].tables:
    if 0x30 in table.cmap:
        table.cmap[0x30] = 'O'

opts = subset.Options()
opts.layout_features = []
opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
opts.notdef_outline = True
opts.glyph_names = False
opts.hinting = False
opts.drop_tables += ['STAT', 'GSUB', 'GPOS', 'GDEF']
sub = subset.Subsetter(opts)
sub.populate(unicodes=[0x30])
sub.subset(font)

# handjet под OFL, производный шрифт остаётся под той же лицензией
copyright_line = [r.toUnicode() for r in font['name'].names if r.nameID == 0][0]
names = {
    0: copyright_line + '. Kassa Zero is a derivative: the letter O mapped to the digit zero.',
    1: 'Kassa Zero',
    2: style,
    3: 'KassaZero-' + style,
    4: 'Kassa Zero ' + style,
    5: 'Version 1.0',
    6: 'KassaZero-' + style,
    13: 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',
    14: 'https://openfontlicense.org',
}
font['name'].names = []
for name_id, text in names.items():
    font['name'].setName(text, name_id, 3, 1, 0x409)

font['OS/2'].usWeightClass = weight
font.flavor = 'woff2'
font.save(out)
