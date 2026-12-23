#! /usr/bin/env python

from setuptools import setup

setup(
    name         = "TechWriter",
    description  = "A package for reading and converting TechWriter documents.",
    author       = "David Boddie",
    author_email = "david@boddie.org.uk",
    url          = "http://www.boddie.org.uk/david/Projects/Python/TechWriter",
    version      = "0.22.2",
    python_requires = ">=3.9",
    license      = "GPL-3.0-or-later",
    entry_points = {"console_scripts": ["tw2text=TechWriter.plaintext:main"]},
    packages     = ["TechWriter",
                    "TechWriter.Writers"],
    scripts      = ["Tools/tw2latex.py",
                    "Tools/tw2html.py",
                    "Tools/tw2odt.py"]
    )
