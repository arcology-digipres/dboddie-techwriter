#!/usr/bin/env python


class Effect:

    def __init__(self, text, style = None):
    
        self.text = text
        self.style = style
    
    def __repr__(self):
    
        if hasattr(self.style, "name"):
            name = self.style.name or "untitled"
        else:
            name = "no"
        return "<Effect ("+name+" style): "+repr(self.text)+">"

class BaseText(Effect):

    def __repr__(self):
    
        return "<BaseText: "+repr(self.text)+">"

class Italic(Effect):

    def __repr__(self):
    
        return "<Italic: "+repr(self.text)+">"

class Bold(Effect):

    def __repr__(self):
    
        return "<Bold: "+repr(self.text)+">"

class MathPhys(Effect):

    def __repr__(self):
    
        return "<MathPhys: "+repr(self.text)+">"

class Greek(Effect):

    def __repr__(self):
    
        return "<Greek: "+repr(self.text)+">"
