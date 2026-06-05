#! /usr/bin/env python3

"""Python utility to print checksums of argument files.

Supports multiple hash algorithms (default: SHA-256).
Use --algorithm md5 for backward compatibility with existing MD5 checksums.
"""


bufsize = 8096
fnfilter = None
rmode = 'rb'

import argparse
import io
import sys
import os
import hashlib

def sum(*files, algorithm='sha256'):
    sts = 0
    if files and isinstance(files[-1], io.IOBase):
        out, files = files[-1], files[:-1]
    else:
        out = sys.stdout
    if len(files) == 1 and not isinstance(files[0], str):
        files = files[0]
    for f in files:
        if isinstance(f, str):
            if f == '-':
                sts = printsumfp(sys.stdin, '<stdin>', out, algorithm) or sts
            else:
                sts = printsum(f, out, algorithm) or sts
        else:
            sts = sum(f, out, algorithm=algorithm) or sts
    return sts

def printsum(filename, out=sys.stdout, algorithm='sha256'):
    try:
        fp = open(filename, rmode)
    except IOError as msg:
        sys.stderr.write(f'{filename}: Can\'t open: {msg}\n')
        return 1
    with fp:
        if fnfilter:
            filename = fnfilter(filename)
        sts = printsumfp(fp, filename, out, algorithm)
    return sts

def printsumfp(fp, filename, out=sys.stdout, algorithm='sha256'):
    m = hashlib.new(algorithm)
    try:
        while 1:
            data = fp.read(bufsize)
            if not data:
                break
            if isinstance(data, str):
                data = data.encode(fp.encoding)
            m.update(data)
    except IOError as msg:
        sys.stderr.write(f'{filename}: I/O error: {msg}\n')
        return 1
    out.write(f'{m.hexdigest()} {filename}\n')
    return 0

def main(args=sys.argv[1:], out=sys.stdout):
    global fnfilter, rmode, bufsize
    parser = argparse.ArgumentParser(
        description='Print checksums of argument files.')
    parser.add_argument('-b', action='store_const', const='rb', dest='mode',
                        help='read files in binary mode (default)')
    parser.add_argument('-t', action='store_const', const='r', dest='mode',
                        help='read files in text mode')
    parser.add_argument('-l', action='store_true',
                        help='print last pathname component only')
    parser.add_argument('-s', type=int, default=bufsize, dest='bufsize',
                        help=f'read buffer size (default {bufsize})')
    parser.add_argument('-a', '--algorithm', default='sha256',
                        help='hash algorithm to use (default: sha256, '
                             'use "md5" for backward compatibility)')
    parser.add_argument('files', nargs='*', default=['-'],
                        help='files to sum; \'-\' or no files means stdin')
    parsed = parser.parse_args(args)

    if parsed.l:
        fnfilter = os.path.basename
    if parsed.mode == 'r':
        rmode = 'r'
    elif parsed.mode == 'rb':
        rmode = 'rb'
    bufsize = parsed.bufsize

    return sum(parsed.files, out, algorithm=parsed.algorithm)

if __name__ == '__main__' or __name__ == sys.argv[0]:
    sys.exit(main(sys.argv[1:], sys.stdout))
