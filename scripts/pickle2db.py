#!/usr/bin/env python3

"""
Synopsis: %(prog)s [-h|-b|-g|-r|-a|-d] [ picklefile ] dbfile

Read the given picklefile as a series of key/value pairs and write to a new
database.  If the database already exists, any contents are deleted.  The
optional flags indicate the type of the output database:

    -a - open using dbm (open any supported format)
    -b - open as bsddb btree file
    -d - open as dbm.ndbm file
    -g - open as dbm.gnu file
    -h - open as bsddb hash file
    -r - open as bsddb recno file

The default is hash.  If a pickle file is named it is opened for read
access.  If no pickle file is named, the pickle input is read from standard
input.

Note that recno databases can only contain integer keys, so you can't dump a
hash or btree database using db2pickle.py and reconstitute it to a recno
database with %(prog)s unless your keys are integers.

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
    parser = argparse.ArgumentParser(description='Convert a pickle file to a database.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('-b', '--btree', action='store_const', const='btree', dest='dbtype',
                       help='open as bsddb btree file')
    group.add_argument('-r', '--recno', action='store_const', const='recno', dest='dbtype',
                       help='open as bsddb recno file')
    group.add_argument('-a', '--anydbm', action='store_const', const='anydbm', dest='dbtype',
                       help='open using dbm (any supported format)')
    group.add_argument('-g', '--gdbm', action='store_const', const='gdbm', dest='dbtype',
                       help='open as gdbm file')
    group.add_argument('-d', '--dbm', action='store_const', const='dbm', dest='dbtype',
                       help='open as dbm.ndbm file')
    group.add_argument('--hash', action='store_const', const='hash', dest='dbtype',
                       help='open as bsddb hash file (default)')
    parser.add_argument('positional', nargs='+', help='[picklefile] dbfile')
    parsed = parser.parse_args(args)

    positional = parsed.positional
    if len(positional) == 1:
        pfile = sys.stdin
        dbfile = positional[0]
    elif len(positional) == 2:
        try:
            pfile = open(positional[0], 'rb')
        except IOError:
            sys.stderr.write(f"Unable to open {positional[0]}\n")
            return 1
        dbfile = positional[1]
    else:
        parser.error("expected 1 or 2 positional arguments")

    dbopen = None
    dbtype = parsed.dbtype
    if dbtype == 'hash' or dbtype is None:
        if bsddb is None:
            if dbtype == 'hash':
                sys.stderr.write("bsddb module unavailable.\n")
                return 1
            sys.stderr.write("bsddb module unavailable - ")
            sys.stderr.write("must specify dbtype.\n")
            return 1
        dbopen = bsddb.hashopen
    elif dbtype == 'btree':
        if bsddb is None:
            sys.stderr.write("bsddb module unavailable.\n")
            return 1
        dbopen = bsddb.btopen
    elif dbtype == 'recno':
        if bsddb is None:
            sys.stderr.write("bsddb module unavailable.\n")
            return 1
        dbopen = bsddb.rnopen
    elif dbtype == 'anydbm':
        if anydbm is None:
            sys.stderr.write("dbm module unavailable.\n")
            return 1
        dbopen = anydbm.open
    elif dbtype == 'gdbm':
        if gdbm is None:
            sys.stderr.write("dbm.gnu module unavailable.\n")
            return 1
        dbopen = gdbm.open
    elif dbtype == 'dbm':
        if dbm is None:
            sys.stderr.write("dbm.ndbm module unavailable.\n")
            return 1
        dbopen = dbm.open

    try:
        db = dbopen(dbfile, 'c')
    except bsddb.error:
        sys.stderr.write("Unable to open %s.  " % dbfile)
        sys.stderr.write("Check for format or version mismatch.\n")
        return 1
    else:
        for k in list(db.keys()):
            del db[k]

    while 1:
        try:
            (key, val) = pickle.load(pfile)
        except EOFError:
            break
        db[key] = val

    db.close()
    pfile.close()

    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
