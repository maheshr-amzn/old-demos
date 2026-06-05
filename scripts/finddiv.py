#! /usr/bin/env python3

"""finddiv - a grep-like tool that looks for division operators.

Usage: finddiv [-l] file_or_directory ...

For directory arguments, all files in the directory whose name ends in
.py are processed, and subdirectories are processed recursively.

This actually tokenizes the files to avoid false hits in comments or
strings literals.

By default, this prints all lines containing a / or /= operator, in
grep -n style.  With the -l option specified, it prints the filename
of files that contain at least one / or /= operator.
"""

import argparse
import os
import sys
import tokenize

def main():
    parser = argparse.ArgumentParser(description='Find division operators in Python files.')
    parser.add_argument('-l', action='store_true', dest='listnames',
                        help='print only filenames containing / or /=')
    parser.add_argument('files', nargs='+', help='files or directories to process')
    args = parser.parse_args()

    exit = None
    for filename in args.files:
        x = process(filename, args.listnames)
        exit = exit or x
    return exit

def usage(msg):
    sys.stderr.write(f"{sys.argv[0]}: {msg}\n")
    sys.stderr.write(f"Usage: {sys.argv[0]} [-l] file ...\n")
    sys.stderr.write(f"Try `{sys.argv[0]} -h' for more information.\n")

def process(filename, listnames):
    if os.path.isdir(filename):
        return processdir(filename, listnames)
    try:
        fp = open(filename)
    except IOError as msg:
        sys.stderr.write(f"Can't open: {msg}\n")
        return 1
    with fp:
        g = tokenize.generate_tokens(fp.readline)
        lastrow = None
        for type, token, (row, col), end, line in g:
            if token in ("/", "/="):
                if listnames:
                    print(filename)
                    break
                if row != lastrow:
                    lastrow = row
                    print(f"{filename}:{row}:{line}", end=' ')

def processdir(dir, listnames):
    try:
        names = os.listdir(dir)
    except OSError as msg:
        sys.stderr.write(f"Can't list directory: {dir}\n")
        return 1
    files = []
    for name in names:
        fn = os.path.join(dir, name)
        if os.path.normcase(fn).endswith(".py") or os.path.isdir(fn):
            files.append(fn)
    files.sort(key=os.path.normcase)
    exit = None
    for fn in files:
        x = process(fn, listnames)
        exit = exit or x
    return exit

if __name__ == "__main__":
    sys.exit(main())
