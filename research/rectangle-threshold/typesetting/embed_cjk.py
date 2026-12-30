"""Add explicit ToUnicode tables for the used Adobe-GB1 CIDs, preserving page contents.

Optional typesetting helper. Tested with pypdf 6.21.4 and pdfminer.six.
Usage: python embed_cjk.py input.pdf output.pdf
"""
from collections import defaultdict
from pathlib import Path
import sys
from pdfminer.converter import PDFPageAggregator
from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer.pdfpage import PDFPage
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject


class Glyphs(PDFPageAggregator):
    def __init__(self, manager):
        super().__init__(manager)
        self.mapping = defaultdict(dict)

    def render_char(self, matrix, font, fontsize, scaling, rise, cid, ncs, graphicstate):
        if 'Fandol' in font.fontname:
            char = font.to_unichr(cid)
            assert char and '\ufffd' not in char
            self.mapping[font.fontname][cid] = char
        return super().render_char(matrix, font, fontsize, scaling, rise, cid, ncs, graphicstate)


def make_cmap(chars):
    lines = ['/CIDInit /ProcSet findresource begin', '12 dict begin', 'begincmap',
             '/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def',
             '/CMapName /Adobe-Identity-UCS def', '/CMapType 2 def',
             '1 begincodespacerange', '<0000> <FFFF>', 'endcodespacerange']
    rows = sorted(chars.items())
    for k in range(0, len(rows), 90):
        block = rows[k:k+90]
        lines.append(f'{len(block)} beginbfchar')
        for cid, text in block:
            lines.append(f'<{cid:04X}> <{text.encode("utf-16be").hex().upper()}>')
        lines.append('endbfchar')
    lines.extend(['endcmap', 'CMapName currentdict /CMap defineresource pop', 'end', 'end', ''])
    cmap = DecodedStreamObject()
    cmap.set_data('\n'.join(lines).encode('ascii'))
    return cmap.flate_encode()


def embed(source, output):
    manager = PDFResourceManager()
    glyphs = Glyphs(manager)
    interpreter = PDFPageInterpreter(manager, glyphs)
    with source.open('rb') as f:
        for page in PDFPage.get_pages(f):
            interpreter.process_page(page)
    original = PdfReader(source)
    writer = PdfWriter(clone_from=original)
    for page in writer.pages:
        for ref in page['/Resources']['/Font'].values():
            font = ref.get_object()
            name = font['/BaseFont'][1:]
            if 'Fandol' not in name or '/ToUnicode' in font:
                continue
            assert font['/Encoding'] == '/Identity-H'
            assert font['/DescendantFonts'][0].get_object()['/CIDSystemInfo']['/Ordering'] == 'GB1'
            cid_name = name.removesuffix('-Identity-H')
            chars = glyphs.mapping.get(name) or glyphs.mapping[cid_name]
            assert chars, (name, list(glyphs.mapping))
            print(name, len(chars))
            font[NameObject('/ToUnicode')] = writer._add_object(make_cmap(chars))
    with output.open('xb') as f:
        writer.write(f)
    result = PdfReader(output)
    assert len(result.pages) == len(original.pages)
    for old, new in zip(original.pages, result.pages):
        assert old.get_contents().get_data() == new.get_contents().get_data()
    assert '矩形并自适应寻边' in result.pages[0].extract_text()


if __name__ == '__main__':
    embed(Path(sys.argv[1]), Path(sys.argv[2]))
