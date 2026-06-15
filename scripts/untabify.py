#! /usr/bin/env python3

"Replace tabs with spaces in argument files.  Print names of changed files."

import os
import sys
import argparse
import tokenize

def main():
    parser = argparse.ArgumentParser(
        description='Replace tabs with spaces in argument files. Print names of changed files.')
    parser.add_argument('-t', type=int, default=8, dest='tabsize',
                        help='tab width (default 8)')
    parser.add_argument('files', nargs='+', help='files to process')
    args = parser.parse_args()

    for filename in args.files:
        process(filename, args.tabsize)


def process(filename, tabsize, verbose=True):
    try:
        with tokenize.open(filename) as f:
            text = f.read()
            encoding = f.encoding
    except IOError as msg:
        print(f"{filename!r}: I/O error: {msg}")
        return
    newtext = text.expandtabs(tabsize)
    if newtext == text:
        return
    backup = filename + "~"
    try:
        os.unlink(backup)
    except OSError:
        pass
    try:
        os.rename(filename, backup)
    except OSError:
        pass
    with open(filename, "w", encoding=encoding) as f:
        f.write(newtext)
    if verbose:
        print(filename)


if __name__ == '__main__':
    main()
