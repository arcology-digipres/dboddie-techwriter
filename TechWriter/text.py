#!/usr/bin/env python


class Effect:

    def __init__(self, text, identifier = None):
    
        self.text = text
        self.identifier = identifier

class BaseText(Effect):

    pass

class Italic(Effect):

    pass

class Bold(Effect):

    pass

class MathPhys(Effect):

    pass

class Greek(Effect):

    pass

