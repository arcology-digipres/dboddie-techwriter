"""Export an EasiWriter or TechWriter document as UTF-8 text."""

import argparse
from contextlib import redirect_stdout
from html.parser import HTMLParser
from io import StringIO
import sys

from .document import Document
from .objects import Matrix
from .Writers.htmlwriter import HTMLWriter

# Acorn Extended Latin-1 replaces the C1 control range with printable glyphs.
# The reserved positions are rendered as replacement characters.
_ACORN_LATIN1 = str.maketrans({
    0x80: "√", 0x81: "Ŵ", 0x82: "ŵ", 0x83: "�", 0x84: "╳", 0x85: "Ŷ",
    0x86: "ŷ", 0x87: "�", 0x88: "⇦", 0x89: "⇨", 0x8A: "⇩", 0x8B: "⇧",
    0x8C: "…", 0x8D: "™", 0x8E: "‰", 0x8F: "•", 0x90: "‘", 0x91: "’",
    0x92: "‹", 0x93: "›", 0x94: "“", 0x95: "”", 0x96: "„", 0x97: "–",
    0x98: "—", 0x99: "−", 0x9A: "Œ", 0x9B: "œ", 0x9C: "†", 0x9D: "‡",
    0x9E: "fi", 0x9F: "fl",
    **{code: None for code in range(0x20) if code not in (9, 10, 13)},
    0x7F: None,
})


class _Paragraphs(HTMLParser):
    """Strip HTML markup while keeping inline text and paragraph boundaries."""

    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in {"p", "div", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"p", "div"}:
            self.parts.append("\n")

    def text(self):
        return "\n\n".join(line.strip() for line in "".join(self.parts).splitlines()
                           if line.strip())


class _TextHTMLWriter(HTMLWriter):
    def write_structure(self, structure):
        if isinstance(structure, Matrix):
            for cell in structure.cell_references():
                try:
                    value = cell.dereference()
                except (IndexError, KeyError):
                    print("Unresolved table cell at %x" % structure.location, file=sys.stderr)
                    continue
                self.write_structure(value)
        else:
            super().write_structure(structure)


def extract_text(path):
    """Return the document text in reading order as recovered by the reader."""
    document = Document(path)
    try:
        html = StringIO()
        _TextHTMLWriter(document).write_body(html)
    finally:
        document.close()
    paragraphs = _Paragraphs()
    # Decode before HTML entity expansion so entities that refer to Unicode
    # characters are not mistaken for Acorn byte values.
    paragraphs.feed(html.getvalue().translate(_ACORN_LATIN1))
    paragraphs.close()
    return paragraphs.text()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document")
    args = parser.parse_args()
    # The original reader writes its diagnostics to stdout.
    with redirect_stdout(sys.stderr):
        text = extract_text(args.document)
    if text:
        sys.stdout.buffer.write((text + "\n").encode("utf-8"))
