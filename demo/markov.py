#!/usr/bin/env python3

"""
Markov chain simulation of words or characters.
"""

class Markov:
    def __init__(self, histsize, choice):
        self.histsize = histsize
        self.choice = choice
        self.trans = {}

    def add(self, state, next):
        self.trans.setdefault(state, []).append(next)

    def put(self, seq):
        n = self.histsize
        add = self.add
        add(None, seq[:0])
        for i in range(len(seq)):
            add(seq[max(0, i-n):i], seq[i:i+1])
        add(seq[len(seq)-n:], None)

    def get(self):
        choice = self.choice
        trans = self.trans
        n = self.histsize
        seq = choice(trans[None])
        while True:
            subseq = seq[max(0, len(seq)-n):]
            options = trans[subseq]
            next = choice(options)
            if not next:
                break
            seq += next
        return seq


def test():
    import sys, random, argparse
    parser = argparse.ArgumentParser(description='Markov chain simulation of words or characters.')
    parser.add_argument('-c', action='store_false', dest='do_words', default=None,
                        help='character mode (default)')
    parser.add_argument('-w', action='store_true', dest='do_words',
                        help='word mode')
    parser.add_argument('-d', action='count', default=1, dest='debug',
                        help='more debugging output')
    parser.add_argument('-q', action='store_const', const=0, dest='debug',
                        help='no debugging output')
    for i in range(10):
        parser.add_argument(f'-{i}', action='store_const', const=i,
                            dest='histsize', help=argparse.SUPPRESS)
    parser.add_argument('files', nargs='*', default=['-'],
                        help='input files (default stdin)')
    args = parser.parse_args()
    histsize = args.histsize if args.histsize is not None else 2
    do_words = args.do_words if args.do_words is not None else False
    debug = args.debug

    m = Markov(histsize, random.choice)
    try:
        for filename in args.files:
            if filename == '-':
                f = sys.stdin
                if f.isatty():
                    print('Sorry, need stdin from file')
                    continue
            else:
                f = open(filename, 'r')
            with f:
                if debug: print('processing', filename, '...')
                text = f.read()
            paralist = text.split('\n\n')
            for para in paralist:
                if debug > 1: print('feeding ...')
                words = para.split()
                if words:
                    if do_words:
                        data = tuple(words)
                    else:
                        data = ' '.join(words)
                    m.put(data)
    except KeyboardInterrupt:
        print('Interrupted -- continue with data read so far')
    if not m.trans:
        print('No valid input files')
        return
    if debug: print('done.')

    if debug > 1:
        for key in m.trans.keys():
            if key is None or len(key) < histsize:
                print(repr(key), m.trans[key])
        if histsize == 0: print(repr(''), m.trans[''])
        print()
    while True:
        data = m.get()
        if do_words:
            words = data
        else:
            words = data.split()
        n = 0
        limit = 72
        for w in words:
            if n + len(w) > limit:
                print()
                n = 0
            print(w, end=' ')
            n += len(w) + 1
        print()
        print()

if __name__ == "__main__":
    test()
