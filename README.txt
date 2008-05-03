=========================
TechWriter Python Package
=========================

:Author: `David Boddie`_
:Date: 2007-08-19

*Note: This text is marked up using reStructuredText formatting. It should be
readable in a text editor but can be processed to produce versions of this
document in other formats.*


.. contents::


Introduction
------------

TechWriter_ is a mathematical word processor for the RISC OS platform that
encourages authors to write documents in a structured style. Unlike other
word processors, in which chapters and sections are created by inserting
styled text in the appropriate places to create headings, TechWriter documents
are collections of nested objects, representing chapters, sections, figures
and other elements.

Although this structured, object-based approach is ideal for certain kinds of
documents and resembles other document creation systems, it is not easy to
convert documents stored in TechWriter's file format to file formats for use
with systems such as LaTeX_ and LyX_. TechWriter can export documents as TeX_
files, but this process doesn't export all the information that some users
require, it can produce TeX markup that isn't suitable for re-use, and it
requires that the document's author is able to use TechWriter to perform the
conversion.

This package aims to help those who want to convert documents written using
TechWriter to other formats, extracting their contents reliably and as
accurately as possible, by providing a package and some tools for use with the
Python_ programming language.


The TechWriter Package
----------------------

A Python package is provided that provides facilities for reading TechWriter
format files (filetype D01 on RISC OS) and extracting information about its
structure and contents.

* The ``document`` module contains the ``Document`` class that is used to
  read TechWriter files and store information about their contents.
* The ``maths`` and ``text`` modules contain classes that encapsulate
  information about mathematical notation and textual effects.
* The ``objects`` module contains classes to represent document structures.
* The ``Writers`` package provides simple implementations of writers for HTML
  and LaTeX, as well as a writer that creates a summary in HTML of the
  contents of a document.


Tools
-----

Currently, only a TechWriter to LaTeX convertor tool (``tw2latex.py``) is
provided in the ``Tools`` directory. Tools that use the ``TechWriter`` package
are expected to be minimal wrappers around the features of the writer modules
they use.


License
-------

The contents of this package are licensed under the GNU General Public License
(version 2 or later)::

    TechWriter, a package for reading and converting TechWriter documents.
    Copyright (C) 2007  David Boddie

    This program is free software; you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation; either version 2 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License along
    with this program; if not, write to the Free Software Foundation, Inc.,
    51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.



.. _TechWriter:     http://www.iconsupport.demon.co.uk/
.. _LaTeX:          http://www.latex-project.org/
.. _LyX:            http://www.lyx.org/
.. _TeX:            http://www.tug.org/
.. _Python:         http://www.python.org/
.. _`David Boddie`: mailto:david@boddie.org.uk
