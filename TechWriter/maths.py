#!/usr/bin/env python

# maths.py - Classes to describe mathematical markup in TechWriter documents.
#
# Copyright (C) 2007  David Boddie
#
# This file is part of the TechWriter Python package.
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.


class MathsObject:

    def __init__(self, *arguments):
    
        self.arguments = arguments

class Group(MathsObject):

    pass

class Division(MathsObject):

    pass

class Sqrt(MathsObject):

    pass

class InlineText(MathsObject):

    pass

class Subscript(MathsObject):

    pass

class Superscript(MathsObject):

    pass

class SubAndSuperscript(MathsObject):

    pass

