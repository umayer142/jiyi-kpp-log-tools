#!/usr/bin/env python3
"""
jiyi_log.py — read JIYI K++ agricultural flight-controller logs.

A K++ log downloaded from Assistant_k++ (Tool -> Log download) is an
ArduPilot DataFlash (.bin) file in which **every byte is XOR'd with 0x37**.
After un-XOR'ing, each message starts with the header 0x00 0xFF
(stock ArduPilot uses 0xA3 0x95). The self-describing FMT message then
defines the layout of every other message type.

This tool decodes that format with no third-party dependencies, so you can
read your OWN flight logs: list message types, dump a type to CSV, or print
the event/message timeline.

Usage:
    python jiyi_log.py LOG.bin                 # summary
    python jiyi_log.py LOG.bin --list          # message types + counts
    python jiyi_log.py LOG.bin --csv ATT       # dump one type to ATT.csv
    python jiyi_log.py LOG.bin --csv ATT -o out.csv
    python jiyi_log.py LOG.bin --events        # EV / ERR / MSG timeline

Not affiliated with JIYI. "JIYI" and "K++" are trademarks of their owners.
For reading your own logs / interoperability only. See DISCLAIMER.md.
"""
import argparse
import csv
import struct
import sys

# DataFlash field type -> (byte size, struct code or None for special)
SIZES = {
    'b': 1, 'B': 1, 'h': 2, 'H': 2, 'i': 4, 'I': 4, 'f': 4, 'd': 8,
    'n': 4, 'N': 16, 'Z': 64, 'c': 2, 'C': 2, 'e': 4, 'E': 4, 'L': 4,
    'M': 1, 'q': 8, 'Q': 8, 'a': 64,
}
STRUCT = {
    'b': '<b', 'B': '<B', 'h': '<h', 'H': '<H', 'i': '<i', 'I': '<I',
    'f': '<f', 'd': '<d', 'c': '<h', 'C': '<H', 'e': '<i', 'E': '<I',
    'L': '<i', 'M': '<B', 'q': '<q', 'Q': '<Q',
}
# fixed-point scale factors (value is stored as an integer)
SCALE = {'c': 0.01, 'C': 0.01, 'e': 0.01, 'E': 0.01, 'L': 1e-7}
STRINGS = {'n': 4, 'N': 16, 'Z': 64}


def _cstr(buf, off, length):
    s = buf[off:off + length]
    z = s.find(0)
    if z != -1:
        s = s[:z]
    return s.decode('latin-1', 'replace')


def detect(raw):
    """Return (xor_key, h1, h2, kind) or None. Counts candidate headers."""
    n = min(len(raw) - 2, 65536)
    x = p = 0
    for i in range(n):
        if (raw[i] ^ 0x37) == 0x00 and (raw[i + 1] ^ 0x37) == 0xFF and (raw[i + 2] ^ 0x37) == 0x80:
            x += 1
        if raw[i] == 0xA3 and raw[i + 1] == 0x95 and raw[i + 2] == 0x80:
            p += 1
    if x >= p and x > 0:
        return (0x37, 0x00, 0xFF, 'K++ (XOR 0x37)')
    if p > 0:
        return (0x00, 0xA3, 0x95, 'ArduPilot (plain)')
    return None


def parse(raw):
    info = detect(raw)
    if info is None:
        raise ValueError('UNKNOWN_FORMAT: not a K++ (XOR 0x37) or ArduPilot DataFlash log')
    xor, h1, h2, kind = info
    buf = bytes(b ^ xor for b in raw) if xor else bytes(raw)

    # FMT (type 128) bootstraps every other format.
    fmts = {128: {'name': 'FMT', 'len': 89, 'fmt': 'BBnNZ',
                  'cols': ['Type', 'Length', 'Name', 'Format', 'Columns']}}
    msgs = {}      # name -> list of dict rows
    order = []     # (name, index) in file order
    i = 0
    n = len(buf)
    skipped = 0
    while i + 3 <= n:
        if buf[i] != h1 or buf[i + 1] != h2:
            i += 1
            skipped += 1
            continue
        t = buf[i + 2]
        f = fmts.get(t)
        if f is None or i + f['len'] > n:
            i += 1
            skipped += 1
            continue
        off = i + 3
        row = {}
        ok = True
        for k, c in enumerate(f['fmt']):
            col = f['cols'][k] if k < len(f['cols']) else 'f%d' % k
            if c in STRINGS:
                v = _cstr(buf, off, SIZES[c])
            elif c == 'a':
                v = list(struct.unpack('<32h', buf[off:off + 64]))
            elif c in STRUCT:
                v = struct.unpack(STRUCT[c], buf[off:off + SIZES[c]])[0]
                if c in SCALE:
                    v *= SCALE[c]
            else:
                ok = False
                break
            row[col] = v
            off += SIZES[c]
        if not ok:
            i += 1
            skipped += 1
            continue
        if t == 128:  # a new format definition
            cols = row['Columns'].split(',') if row['Columns'] else []
            fmts[row['Type']] = {'name': row['Name'], 'len': row['Length'],
                                 'fmt': row['Format'], 'cols': cols}
        name = f['name']
        msgs.setdefault(name, []).append(row)
        order.append((name, len(msgs[name]) - 1))
        i += f['len']

    formats = {fmts[k]['name']: fmts[k] for k in fmts}
    return {'kind': kind, 'msgs': msgs, 'order': order,
            'formats': formats, 'skipped': skipped, 'bytes': len(raw)}


def cmd_summary(d):
    print('Format : %s' % d['kind'])
    print('Size   : %d bytes' % d['bytes'])
    print('Types  : %d message types, %d messages, %d bytes skipped'
          % (len(d['msgs']), sum(len(v) for v in d['msgs'].values()), d['skipped']))
    top = sorted(d['msgs'].items(), key=lambda kv: -len(kv[1]))[:12]
    print('Most common:')
    for name, rows in top:
        print('  %-6s %d' % (name, len(rows)))


def cmd_list(d):
    for name in sorted(d['msgs']):
        f = d['formats'].get(name, {})
        cols = ','.join(f.get('cols', []))
        print('%-6s %6d   %s' % (name, len(d['msgs'][name]), cols))


def cmd_csv(d, typ, out):
    rows = d['msgs'].get(typ)
    if not rows:
        sys.exit('No message type %r in this log. Try --list.' % typ)
    cols = d['formats'][typ]['cols'] or list(rows[0].keys())
    out = out or (typ + '.csv')
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            w.writerow([' '.join(map(str, r[c])) if isinstance(r.get(c), list) else r.get(c, '')
                        for c in cols])
    print('Wrote %d rows to %s' % (len(rows), out))


def cmd_events(d):
    # Print EV, ERR and MSG rows in file order (the human-readable timeline).
    want = {'EV', 'ERR', 'MSG', 'MODE'}
    for name, idx in d['order']:
        if name not in want:
            continue
        r = d['msgs'][name][idx]
        if name == 'MSG':
            print('MSG  %s' % r.get('Message', r))
        elif name == 'EV':
            print('EV   %s' % r.get('Id', r))
        elif name == 'ERR':
            print('ERR  Subsys=%s ECode=%s' % (r.get('Subsys'), r.get('ECode')))
        elif name == 'MODE':
            print('MODE %s' % r.get('Mode', r))


def main(argv=None):
    ap = argparse.ArgumentParser(description='Read JIYI K++ / ArduPilot DataFlash logs.')
    ap.add_argument('log', help='path to the .bin log file')
    ap.add_argument('--list', action='store_true', help='list message types and counts')
    ap.add_argument('--csv', metavar='TYPE', help='dump one message type to CSV')
    ap.add_argument('-o', '--out', help='output CSV path (with --csv)')
    ap.add_argument('--events', action='store_true', help='print EV/ERR/MSG/MODE timeline')
    a = ap.parse_args(argv)

    with open(a.log, 'rb') as fh:
        raw = fh.read()
    d = parse(raw)

    if a.list:
        cmd_list(d)
    elif a.csv:
        cmd_csv(d, a.csv, a.out)
    elif a.events:
        cmd_events(d)
    else:
        cmd_summary(d)


if __name__ == '__main__':
    main()
