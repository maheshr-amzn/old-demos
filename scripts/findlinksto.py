#! /usr/bin/env python3

# findlinksto
#
# find symbolic links to a path matching a regular expression

import argparse
import os
import sys
import re

def main():
    parser = argparse.ArgumentParser(
        description='Find symbolic links to a path matching a regular expression.')
    parser.add_argument('pattern', help='regular expression pattern to match link targets')
    parser.add_argument('directories', nargs='+', help='directories to search')
    args = parser.parse_args()

    prog = re.compile(args.pattern)
    for dirname in args.directories:
        os.walk(dirname, visit, prog)

def visit(prog, dirname, names):
    if os.path.islink(dirname):
        names[:] = []
        return
    if os.path.ismount(dirname):
        print('descend into', dirname)
    for name in names:
        name = os.path.join(dirname, name)
        try:
            linkto = os.readlink(name)
            if prog.search(linkto) is not None:
                print(name, '->', linkto)
        except OSError:
            pass

if __name__ == '__main__':
    main()
