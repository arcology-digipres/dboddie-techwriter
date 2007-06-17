#!/usr/bin/env python

import sys

from TechWriter import document
from TechWriter.Writers import latexwriter

if __name__ == "__main__":

    if len(sys.argv) != 3:
        sys.stderr.write("Usage: %s <input file> <output file>\n" % sys.argv[0])
        sys.exit(1)
    
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2]
    
    doc = document.Document(input_file)
    writer = latexwriter.LaTeXWriter(doc)
    writer.write(output_file)
    sys.exit()
