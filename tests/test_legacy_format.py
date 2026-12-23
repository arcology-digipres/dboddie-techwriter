"""Synthetic records covering layout differences between Writer versions."""

from contextlib import redirect_stdout
from io import BytesIO, StringIO
import struct
import unittest
from unittest.mock import Mock

from TechWriter.document import Document
from TechWriter.objects import Document as DocumentRoot, Matrix, Style, Text


def reader(data, version):
    document = Document.__new__(Document)
    document.input_file = BytesIO(data)
    document.length = len(data)
    document.version = version
    document.early_v8_layout = version == 8
    document.structures = {}
    document.objects = {}
    return document


class LegacyFormatTest(unittest.TestCase):
    def test_version_4_uses_earlier_reference_offset_and_keeps_duplicate_slots(self):
        header = bytearray(0x300)
        for position, value in ((0x20, 0x160), (0x28, 0x1c0), (0x2c, 0x1c0),
                                (0x30, 0x200), (0xa8, 0x280), (0xc0, 1)):
            struct.pack_into("<I", header, position, value)
        document = reader(header, 4)
        document.read_main_table()
        self.assertEqual(document.structures["main table"][:5],
                         [0x160, None, 0x1c0, 0x1c0, 0x200])
        self.assertEqual(document.structures["area offsets"],
                         [(0x160, False), (0x1c0, False), (0x200, True), (0x280, True)])

    def test_version_8_layout_is_selected_using_the_root_metadata(self):
        from TechWriter.document import Area, ValidPair

        for early in (False, True):
            with self.subTest(early=early):
                data = bytearray(0x60)
                struct.pack_into("<HH", data, 0x20, 3, 0x109)
                offset = 0x20 + 26 + (6 if early else 0)
                struct.pack_into("<HB", data, offset, 3, 9)
                document = reader(data, 8)
                pair = ValidPair(0x20, 26)
                pair.finish = len(data)
                area = Area(document, 0x10, len(data), True)
                area.table = [pair]
                document.structures = {
                    "main table": [None, None, None, None, 0x10],
                    "areas": {0x10: area},
                    "styles": {0x109: Style("Document", 8, 0, 0, None)},
                }
                self.assertEqual(document._detect_version_8_layout(), early)

    def test_structure_reads_children_and_indexes_actual_metadata(self):
        for version, stored_offset, body, expected in (
            (4, 18, struct.pack("<HH", 4, 7), (4, 7)),
            (8, 28, bytes(8) + struct.pack("<HHH", 4, 7, 1), (4, 7, 1)),
            (11, 30, bytes(8) + struct.pack("<HHH", 4, 7, 1), (4, 7, 1)),
        ):
            with self.subTest(version=version):
                header_size = 14 if version == 4 else 16
                header = struct.pack("<HH", 1, 0x109) + bytes(header_size - 4)
                metadata = struct.pack("<H", 1) + bytes(10)
                record = header + body + metadata
                document = reader(record, version)
                document.structures["styles"] = {0x109: Style("Document", 8, 0, 0, None)}
                document.dereference = Mock(return_value="paragraph")
                root = document.read_structure(0, stored_offset, len(record))
                document.dereference.assert_called_once_with(*expected)
                self.assertEqual(root.objects, ["paragraph"])
                self.assertIs(document.objects[header_size + len(body)], root)

    def test_version_4_and_8_keep_first_character_of_text(self):
        for version in (4, 5, 8, 11):
            with self.subTest(version=version):
                payload = b"Hello\r"
                language = b"\x01" if version in (4, 5, 8) else b"\x01\x00"
                header = struct.pack("<HH", 0, 0x206) + bytes(7)
                header += len(payload).to_bytes(3, "little") + language
                record = header + payload + b"\x01\x00"
                document = reader(record, version)
                document.structures["styles"] = {0x206: Style("Text", 4, 8, 0, None)}
                text = document.read_definition(0, len(header) + len(payload), len(record))
                self.assertEqual(text.text, "Hello\r")

    def test_root_fallback_uses_length_checked_references(self):
        data = bytearray(0x140)
        # A separator follows the second block, which has no root. Only the
        # first block references the root with the correct stored extent.
        struct.pack_into("<IIII", data, 0xa8, 0xc0, 0xd0, 0, len(data))
        struct.pack_into("<III", data, 0xc0, 8, 0x40, 20)
        struct.pack_into("<III", data, 0xd0, 8, 0x40, 19)
        document = reader(data, 8)
        root = DocumentRoot(None, "", 0x20)
        root.extent = 20
        document.objects[0x40] = root
        document.read_reference_area(0x20, len(data))
        self.assertIs(document.document_structure, root)

    def test_damaged_trailing_reference_block_keeps_a_verified_root(self):
        data = bytearray(0x140)
        struct.pack_into("<IIII", data, 0xa8, 0xc0, 0xd0, 0, len(data))
        struct.pack_into("<III", data, 0xc0, 8, 0x40, 20)
        struct.pack_into("<I", data, 0xd0, 0xfffffff8)
        document = reader(data, 11)
        root = DocumentRoot(None, "", 0x20)
        root.extent = 20
        document.objects[0x40] = root
        with redirect_stdout(StringIO()) as diagnostic:
            document.read_reference_area(0x20, len(data))
        self.assertIn("Invalid reference block", diagnostic.getvalue())
        self.assertIs(document.document_structure, root)

    def test_old_style_index_keeps_unnamed_styles_between_named_entries(self):
        data = bytes(0x20) + b"\x03\x00"
        data += b"\x05\x00\x00\x01\x09\x01\x00First"
        data += b"\x00\x08\x01\x01\x06\x07\x00"
        data += b"\x04\x08\x00\x02\x06\x0c\x00Date"
        document = reader(data, 4)
        document.structures["main table"] = [None] * 6 + [0x100]
        styles = document.read_styles_list(len(data))
        self.assertEqual([(key, style.name) for key, style in styles.items()],
                         [(0xc06, "Date"), (0x706, ""), (0x109, "First")])

    def test_inline_text_survives_a_missing_style(self):
        document = reader(b"", 11)
        document.dereference = Mock(side_effect=IndexError)
        style = Style("Text", 4, 8, 0, None)
        inline_style = b"\x01\x00\x00\x02\x00\x00\x01\x01\x00\x01\x00"
        text = Text(document, style, inline_style.decode("latin-1"), "Hello", "", 0)
        with redirect_stdout(StringIO()):
            self.assertEqual("".join(part.text for part in text.inline_styles()), "Hello")

    def test_table_exports_cell_text_in_stored_order(self):
        from TechWriter.plaintext import _TextHTMLWriter
        document = reader(b"", 11)
        style = Style("Text", 4, 8, 0, None)
        document.dereference = Mock(side_effect=[
            Text(document, style, "", "First", "", 0),
            Text(document, style, "", "Second", "", 0),
        ])
        inline = bytearray(69)
        inline[0x1b] = 2
        struct.pack_into("<HHH", inline, 31, 0, 1, 0)
        struct.pack_into("<HHH", inline, 63, 0, 2, 0)
        document.document_structure = Matrix(
            document, style, inline.decode("latin-1"), "", "\x01\x00", 0)
        output = StringIO()
        _TextHTMLWriter(document).write_body(output)
        self.assertLess(output.getvalue().index("First"), output.getvalue().index("Second"))

    def test_matrix_ignores_tail_bytes_that_cannot_hold_a_reference(self):
        inline = bytearray(66)
        inline[0x1b] = 1
        struct.pack_into("<HHH", inline, 31, 4, 2, 0)
        table = Matrix(None, None, inline.decode("latin-1"), "", "\x01\x00", 0)
        self.assertEqual(len(table.objects), 1)
        self.assertEqual(table.objects[0][0].table_position, 2)
