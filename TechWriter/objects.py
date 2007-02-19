#!/usr/bin/env python

import struct

from TechWriter.maths import *
from TechWriter.text import *

# Document objects

class Object:
    
    def read_word(self, text):
    
        return struct.unpack("<I", text[:4])[0]

    def read_half_word(self, text):
    
        return struct.unpack("<H", text[:4])[0]

class StyleType:

    def __init__(self, name, value):
    
        self.name = name
        self.type = value
    
    def __repr__(self):
    
        return "<StyleType: %s (%i)>" % (self.name, self.type)

class StyleInfo:

    Document = StyleType("Document", 0)
    Chapter = StyleType("Chapter", 1)
    Section = StyleType("Section", 2)
    List = StyleType("List", 3)
    Figure = StyleType("Figure", 4)
    Table = StyleType("Table", 5)
    Maths = StyleType("Maths", 6)
    Picture = StyleType("Picture", 7)
    Text = StyleType("Text", 8)
    Note_Area = StyleType("Note_Area", 23)
    Note = StyleType("Note", 24)
    Matrix = StyleType("Matrix", 25)
    Unknown = StyleType("Unknown", -1)
    
    types = {
        0: Document,
        1: Chapter,
        2: Section,
        3: List,
        4: Figure,
        5: Table,
        6: Maths,
        7: Picture,
        8: Text,
        23: Note_Area,
        24: Note,
        25: Matrix
        }

class Style(StyleInfo):

    def __init__(self, name, length, structure_type, location, reference, others = ()):
    
        self.name = name
        self.pair = (length, structure_type)
        self.length = length
        self.type = self.types.get(structure_type, self.Unknown)
        self.location = location
        self.definition = reference
        self.others = others

unknown_style = Style("[unknown]", -1, -1, -1, ())

class Picture(Object):

    def __init__(self, document, style, length, metadata, location):
    
        self.document = document
        self.style = style
        self.length = length
        self.metadata = metadata
        self.location = location
    
    def picture_data(self):
    
        try:
            # The length of the data (not stored since it appears to be
            # padding) is actually the index into the table of the area
            # containing all the picture data.
            offset = self.length
            return self.document.structures["pictures"][offset]
        
        except IndexError:
            return None

class Text(Object):

    def __init__(self, document, style, inline_style_data, text, metadata, location):
    
        self.document = document
        self.style = style
        self.inline_style_data = inline_style_data
        self.text = text
        self.metadata = metadata
        self.location = location
    
    def inline_styles(self):
    
        styles = []
        prefix = []
        current = 0
        text = ""
        for i in range(0, len(self.inline_style_data), 11):
            piece = self.inline_style_data[i:i + 11]
            if len(piece) < 11:
                prefix.append(piece)
                break
            
            offset = self.read_word(piece[0:3]+"\x00")
            length = self.read_word(piece[3:6]+"\x00")
            table = ord(piece[6]), ord(piece[7])
            entry = ord(piece[8]), ord(piece[9]), ord(piece[10])
            if entry[0] != 0 or entry[2] != 0:
                prefix.append(piece)
                continue
            
            styles.append(BaseText(self.text[current:offset]))
            
            # Use either the first or the second table value, but probably
            # not both, to figure out what the style information means. ###
            
            if table[1] == 1:
                ### In the Petschek document, the effect may be defined as the
                # entry[1] element of the table in the area at 0x7da2 (offset
                # 6 in the main table).
                style_data = Reference(self.document, 6, entry[1], 0).dereference()
                styles.append(Effect(self.text[offset:offset + length], style_data))
                
                # The last byte of the metadata of the referenced style may
                # contain information about which effect is to be used.
                #styles.append(Effect(self.text[offset:offset + length], entry))
            
            else:
                if table[1] == 2:
                    styles.append(Reference(self.document, table[1], entry[1], 0).dereference())
                elif table[0] == 3:
                    # Looks like a page number.
                    print "Unknown style type (%x) at offset %x in structure at %x" % (table[1], i + 7, self.location)
                else:
                    print "Unknown style type (%x) at offset %x in structure at %x" % (table[1], i + 7, self.location)
                
                styles.append(BaseText(self.text[offset:offset + length]))
            
            current = offset + length
        
        styles.append(BaseText(self.text[current:]))
        return prefix + styles

class Maths(Object):

    command = {
        0x06: "division", 0x09: "inline text",
        0x26: "equation alignment",
        0x87: "subscript", 0x47: "superscript",
        0xc1: "sqrt",
        0xc7: "super and subscript"
        }
    
    def __init__(self, document, style, text, metadata, location):
    
        self.document = document
        self.style = style
        self.text = text
        self.metadata = metadata
        self.location = location
    
    def parse(self):
    
        self.current_font = ord(self.text[1])
        self.commands = []
        
        i = 3
        #print "->"
        i, text = self._parse(i)
        #print text
        self.data = text
        return text
    
    def _parse(self, i, remaining = -1):
    
        text = []
        while i < len(self.text) and remaining != 0:
        
            char_type = ord(self.text[i])
            char = self.text[i + 1]
            count = ord(self.text[i + 2])
            #print i, remaining, hex(char_type), repr(char)
            
            if char_type & 0xb == 0xb and char != "\x00":
                # Not sure about the font/count relationship.
                if count >= 5:
                    self.current_font = count
                
                if self.current_font == 5:
                    text.append(BaseText(char))
                elif self.current_font == 6:
                    text.append(Italic(char))
                elif self.current_font == 7:
                    text.append(MathPhys(char))
                elif self.current_font == 8:
                    text.append(BaseText(char))
                elif self.current_font == 9: # May be able to do something with bit combinations.
                    text.append(Bold(char))
                else:
                    text.append(BaseText(char))
                i += 4
            
            elif count == 0:
                # A command with following arguments.
                if char_type & 0x20:
                    # Equation alignment flag is set.
                    char_type = char_type & ~0x20
                
                if char_type == 0xc1:
                    # Square root
                    self.commands.append(self.command[char_type])
                    i, (a1,) = self._parse(i + 4, 1)
                    text.append(Sqrt(a1))
                
                elif char_type == 0x06:
                    # Division
                    self.commands.append(self.command[char_type])
                    i, (a1, a2) = self._parse(i + 4, 2)
                    text.append(Division(a1, a2))
                
                elif char_type == 0x09:
                    # Inline text
                    self.commands.append(self.command[char_type])
                    # The character contains an index into what appears to be
                    # the first block in the reference area or, alternatively,
                    # an index into the first area in the document.
                    # (It may not always be the first of either, of course.)
                    reference = Reference(self.document, ord(self.text[i+3]),
                                          ord(char), 0)
                    #print reference.table, reference.table_position
                    text.append(InlineText(reference.dereference().text))
                    i += 4
                
                # Note: For subscript and superscript, it may be that, if
                # the first argument (corresponding to the symbol to which
                # the script is attached) has a count of 2 or greater, the
                # second character in the argument is actually placed above
                # or below the symbol.
                
                elif char_type == 0x87:
                    # Subscript
                    self.commands.append(self.command[char_type])
                    i, (a1, a2) = self._parse(i + 4, 2)
                    text.append(Subscript(a1, a2))
                
                elif char_type == 0x47:
                    # Superscript
                    self.commands.append(self.command[char_type])
                    i, (a1, a2) = self._parse(i + 4, 2)
                    text.append(Superscript(a1, a2))
                
                elif char_type == 0xc7:
                    # Superscript and subscript (perhaps could be handled by
                    # checking for the flags used in the previous two cases)
                    self.commands.append(self.command[char_type])
                    i, (a1, a2, a3) = self._parse(i + 4, 3)
                    text.append(SubAndSuperscript(a1, a2, a3))
                
                else:
                    # Unsupported command
                    print "Command %x unknown at %x (offset %x)" % (char_type, self.location, i)
                    self.commands.append(None)
                    i, args = self._parse(i + 4, 2)
                    text += args
                    i += 4
                
                command = self.commands.pop()
            
            else:
                # An argument or argumentless command
                i, new_text = self._parse(i + 4, count)
                #if char_type == 0x0e:
                #    text.append("".join(map(lambda t: t.text, new_text)))
                #else:
                if True:
                    text.append(new_text)
                # The index will have been updated by this call.
            
            if remaining > 0:
                remaining -= 1
        
        return i, text
    

class StyleData(Object, StyleInfo):

    def __init__(self, name, identifier, text, metadata, location):
    
        self.name = name
        self.type = identifier
        self.text = text
        self.metadata = metadata
        self.location = location
    
    def info(self):
    
        style_type = ord(self.metadata[5])
        
        if (style_type & 1) != 0:
            # Font change
            next = 13
            font = True
            length = ord(self.metadata[3])
        else:
            next = 12
            font = False
        
        if (style_type & 2) != 0:
        
            font_height = self.read_half_word(self.metadata[next:next+2])
            font_height /= 4096.0
            font_width = self.read_half_word(self.metadata[next+2:next+4])
            font_width /= 4096.0
            next += 4
        
        if font:
        
            next += 1
            font_name = self.metadata[next:next + length]
        
        if style_type & 4:
        
            bold = (ord(self.metadata[-1]) & 0x04) != 0
            italic = (ord(self.metadata[-1]) & 0x08) != 0
        
        if style_type & 0x10: # Maybe 0x18
        
            upper_case = (ord(self.metadata[-1]) & 0x0f) == 1
            lower_case = (ord(self.metadata[-1]) & 0x0f) == 2
            initial_caps = (ord(self.metadata[-1]) & 0x0f) == 3
        
        if (ord(self.metadata[7]) & 0x04) != 0:
        
            country = ord(self.metadata[-1])
        
        if (ord(self.metadata[7]) & 0x08) != 0:
        
            red = ord(self.metadata[-3])
            green = ord(self.metadata[-2])
            blue = ord(self.metadata[-1])
        
        print locals()


# Picture data objects

class PictureData(Object):

    def __init__(self, data, location):
    
        self.data = data
        self.location = location

class DrawFile(PictureData):

    pass


# Structures that are used to hold other objects - chapters, sections,
# tables, etc.

class Structure(Object):

    def __init__(self, style, metadata, location):
    
        self.style = style
        self.metadata = metadata
        self.location = location
        self.objects = []
    
    def add_object(self, obj):
    
        self.objects.append(obj)
    
    def __iter__(self):
    
        return StructureIterator(self, 0)
    
    def __next__(self, position):
    
        """__next__(self, position)
        
        Special method specific to Structure subclasses so that the same
        iterator can be used with all of them, but extended by individual
        classes as required.
        """
        try:
            return self.objects[position], position + 1
        except IndexError:
            raise StopIteration
    
    def __replace__(self, position, item):
    
        """__replace__(self, position, item)
        
        Special method specific to Structure subclasses to allow the same
        iterator to be used to replace items in a structure.
        """
        self.objects[position] = item

class StructureIterator:

    def __init__(self, structure, position):
    
        self.structure = structure
        self.position = position
        self.previous = None
    
    def next(self):
    
        self.previous = self.position
        item, self.position = self.structure.__next__(self.position)
        return item
    
    def replace(self, item):
    
        self.structure.__replace__(self.previous, item)

class Document(Structure):

    pass

class TitledStructure(Structure):

    pass

class Chapter(TitledStructure):

    pass

class Section(TitledStructure):

    pass

class List(Structure):

    pass

class Figure(Structure):

    pass

class Note_Area(Structure):

    pass

class Note(Structure):

    pass

class Matrix(Structure):
    
    def __init__(self, document, style, inline_style_data, text, metadata, location):
    
        self.document = document
        self.style = style
        self.inline_style_data = inline_style_data
        self.text = text
        self.metadata = metadata
        self.location = location
        self.read_data()
    
    def read_data(self):
    
        # The number of rows is found at offset 0x17 and the total number of
        # items is at offset 0x1b. We can also obtain the number of rows from
        # the metadata.
        self.rows = self.read_half_word(self.metadata[:2])
        total = ord(self.inline_style_data[0x1b])
        self.columns = divmod(total, self.rows)[0]
        
        self.objects = []
        row = []
        # Start at offset 0x1f and decode the references that occur every 32
        # bytes.
        for i in range(31, len(self.inline_style_data), 32):
            table = self.read_half_word(self.inline_style_data[i:i+2])
            table_position = self.read_half_word(self.inline_style_data[i+2:i+4])
            unknown = self.read_half_word(self.inline_style_data[i+4:i+6])
            reference = Reference(self.document, table, table_position, unknown)
            row.append(reference)
            if len(row) == self.columns:
                self.objects.append(row)
                row = []
    
    def __iter__(self):
    
        return StructureIterator(self, (0, 0))
    
    def __next__(self, position):
    
        try:
            row, column = position
            items = self.objects[row]
            item = items[column]
            column += 1
            if column == self.columns:
                column = 0
                row += 1
            return item, (row, column)
        except IndexError:
            raise StopIteration
    
    def __replace__(self, position, item):
    
        row, column = position
        self.objects[row][column] = item

class Table(Matrix):

    pass


# Other objects

class Reference:

    def __init__(self, document, table, table_position, unknown):
    
        self.document = document
        self.table = table
        self.table_position = table_position
        self.unknown = unknown
    
    def dereference(self):
    
        return self.document.dereference(self.table, self.table_position, self.unknown)
    
    def __repr__(self):
    
        try:
            text = repr(self.dereference())
            return text[:1] + "Reference to " + text[1:]
        except (KeyError, IndexError):
            return "<Reference %i:%i:%i>" % (self.table, self.table_position, self.unknown)


# Factory objects

def ObjectFactory(object_type):

    types = {
        0: Document,
        1: Chapter,
        2: Section,
        3: List,
        4: Figure,
        5: Table,
        6: Maths,
        7: Picture,
        8: Text,
        23: Note_Area,
        24: Note,
        25: Matrix
        }
    
    return types.get(object_type, Structure)
