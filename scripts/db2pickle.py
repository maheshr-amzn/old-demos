#!/usr/bin/env python3

"""
Synopsis: %(prog)s [-h|-g|-b|-r|-a] dbfile [ picklefile ]

Convert the database file given on the command line to a pickle
representation.  The optional flags indicate the type of the database:

    -a - open using dbm (any supported format)
    -b - open as bsddb btree file
    -d - open as dbm file
    -g - open as gdbm file
    -h - open as bsddb hash file
    -r - open as bsddb recno file

The default is hash.  If a pickle file is named it is opened for write
access (deleting any existing data).  If no pickle file is named, the pickle
output is written to standard output.

"""

import argparse
try:
    import bsddb
except ImportError:
    bsddb = None
try:
    import dbm.ndbm as dbm
except ImportError:
    dbm = None
try:
    import dbm.gnu as gdbm
except ImportError:
    gdbm = None
try:
    import dbm.ndbm as anydbm
except ImportError:
    anydbm = None
import sys
try:
    import pickle as pickle
except ImportError:
    import pickle

prog = sys.argv[0]

def usage():
    sys.stderr.write(__doc__ % globals())

def main(args):
    parser = argparse.ArgumentParser(
        description='Convert a database file to pickle representation.')
    parser.add_argument('-b', '--btree', action='store_const', const='btree',
                        dest='dbtype', help='open as bsddb btree file')
    parser.add_argument('-d', '--dbm', action='store_const', const='dbm',
                        dest='dbtype', help='open as dbm file')
    parser.add_argument('-g', '--gdbm', action='store_const', const='gdbm',
                        dest='dbtype', help='open as gdbm file')
    parser.add_argument('-a', '--anydbm', action='store_const', const='anydbm',
                        dest='dbtype', help='open using dbm (any format)')
    parser.add_argument('-r', '--recno', action='store_const', const='recno',
                        dest='dbtype', help='open as bsddb recno file')
    parser.add_argument('--hash', action='store_const', const='hash',
                        dest='dbtype', help='open as bsddb hash file (default)')
    parser.add_argument('dbfile', help='database file to convert')
    parser.add_argument('picklefile', nargs='?', help='output pickle file (default: stdout)')
    parsed = parser.parse_args(args)

    if parsed.picklefile:
        try:
            pfile = open(parsed.picklefile, 'wb')
        except IOError:
            sys.stderr.write("Unable to open %s\n" % parsed.picklefile)
            return 1
    else:
        pfile = sys.stdout

    dbtype = parsed.dbtype or 'hash'
    dbopen = None
    if dbtype == 'hash':
        try:
            dbopen = bsddb.hashopen
        except AttributeError:
            sys.stderr.write("bsddb module unavailable.\n")
            return 1
    elif dbtype == 'btree':
        try:
            dbopen = bsddb.btopen
        except AttributeError:
            sys.stderr.write("bsddb module unavailable.\n")
            return 1
    elif dbtype == 'recno':
        try:
            dbopen = bsddb.rnopen
        except AttributeError:
            sys.stderr.write("bsddb module unavailable.\n")
            return 1
    elif dbtype == 'anydbm':
        try:
            dbopen = anydbm.open
        except AttributeError:
            sys.stderr.write("dbm module unavailable.\n")
            return 1
    elif dbtype == 'gdbm':
        try:
            dbopen = gdbm.open
        except AttributeError:
            sys.stderr.write("dbm.gnu module unavailable.\n")
            return 1
    elif dbtype == 'dbm':
        try:
            dbopen = dbm.open
        except AttributeError:
            sys.stderr.write("dbm.ndbm module unavailable.\n")
            return 1

    if dbopen is None:
        if bsddb is None:
            sys.stderr.write("bsddb module unavailable - ")
            sys.stderr.write("must specify dbtype.\n")
            return 1
        else:
            dbopen = bsddb.hashopen

    try:
        db = dbopen(parsed.dbfile, 'r')
    except bsddb.error:
        sys.stderr.write("Unable to open %s.  " % parsed.dbfile)
        sys.stderr.write("Check for format or version mismatch.\n")
        return 1

    for k in db.keys():
        pickle.dump((k, db[k]), pfile, 1==1)

    db.close()
    pfile.close()

    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
