#! /usr/bin/env python3

"""Reverse grep.

Usage: rgrep [-i] pattern file
"""

import sys
import re
import argparse


def main():
    bufsize = 64 * 1024
    parser = argparse.ArgumentParser(description='Reverse grep.')
    parser.add_argument('-i', action='store_true', dest='ignorecase',
                        help='case-insensitive matching')
    parser.add_argument('pattern', help='regular expression pattern')
    parser.add_argument('filename', help='file to search')
    args = parser.parse_args()

    reflags = re.IGNORECASE if args.ignorecase else 0
    try:
        prog = re.compile(args.pattern, reflags)
    except re.error as msg:
        usage(f"error in regular expression: {msg}")
    try:
        f = open(args.filename)
    except IOError as msg:
        usage(f"can't open {args.filename!r}: {msg}", 1)
    with f:
        f.seek(0, 2)
        pos = f.tell()
        leftover = None
        while pos > 0:
            size = min(pos, bufsize)
            pos = pos - size
            f.seek(pos)
            buffer = f.read(size)
            lines = buffer.split("\n")
            del buffer
            if leftover is None:
                if not lines[-1]:
                    del lines[-1]
            else:
                lines[-1] = lines[-1] + leftover
            if pos > 0:
                leftover = lines[0]
                del lines[0]
            else:
                leftover = None
            for line in reversed(lines):
                if prog.search(line):
                    print(line)


def usage(msg, code=2):
    sys.stdout = sys.stderr
    print(msg)
    print(__doc__)
    sys.exit(code)


if __name__ == '__main__':
    main()
