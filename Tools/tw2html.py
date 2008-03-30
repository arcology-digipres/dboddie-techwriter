#!/usr/bin/env python

import sys

from TechWriter import document
from TechWriter.Writers import htmlwriter

if __name__ == "__main__":

    if len(sys.argv) != 4:
        sys.stderr.write("Usage: %s <input file> <output HTML file> <output CSS file>\n" % sys.argv[0])
        sys.exit(1)
    
    else:
        input_file = sys.argv[1]
        output_html_file = sys.argv[2]
        output_css_file = sys.argv[3]
    
    doc = document.Document(input_file)
    writer = htmlwriter.HTMLWriter(doc)
    writer.write(output_html_file, output_css_file)
    sys.exit()
