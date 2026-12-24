#!/usr/bin/env python3
'''EUP's download site (eup.1in1e6.com), plain HTML 3.2 for classic Macs, built from the
release files in <site>/download: EUP-VERSION.image (the EUP Program Disk), EUP-VERSION.hqx
and .bin (EUP alone), Installer-Shell-VERSION.hqx and .bin, and eup-VERSION.tar.gz and .zip
(the source, for the eup command). Only the newest few releases are listed (SHOWN). What's new
in each comes from CHANGES.md, and the newest disk's part number from disk/Read Me, in this
checkout, which the release workflow builds the site from.
python3 tools/site.py <site dir>     writes <site dir>/index.html, changes.html, and CNAME'''

import html, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
top = os.path.join(here, '..')

SHOWN = 3   # releases on the page: the newest, and the two before it
DOMAIN = 'eup.1in1e6.com'
# (file name pattern, what it is), in the order they're listed
KINDS = [('EUP-%s.image', 'EUP Program Disk, disk image'),
         ('EUP-%s.hqx', 'EUP, BinHex'), ('EUP-%s.bin', 'EUP, MacBinary'),
         ('Installer-Shell-%s.hqx', 'Installer Shell, BinHex'), ('Installer-Shell-%s.bin', 'Installer Shell, MacBinary'),
         ('eup-%s.tar.gz', 'source for the eup command, tar.gz'), ('eup-%s.zip', 'source for the eup command, zip')]

# From README.md and disk/Read Me, as they are
INTRO = ('EUP (<I>Ex uno plura</I>, "out of one, many"; said "youp") makes installers for classic Macs. Put an '
         'INI file and the files to install in a folder; EUP makes an installer application from it, with '
         'the same window and steps for every installer: install types in a pop-up (Easy, Minimal, Custom, '
         'or your own), a custom list with checkboxes and sizes, the disk space, Install Location with '
         'Choose&#8230;, a progress window with Cancel, upgrades that remove old names, and, if you want them, a '
         'screen about the software and a license to agree to.')
FROM = 'From OneInAMillion Software, makers of Mill. Freeware, MIT.'
REQUIREMENTS = ['EUP and the installers it makes need a Mac Plus or later and System 6.0.3 or later.',
                'EUP needs 512K of memory.']

# The page's own words. DRAFT: waiting for the user's wording.
WHICH = ('Most people want the EUP Program Disk. The Installer Shell alone is for builds that fetch it, '
         'and the source is for building the eup command.')
SOURCE = 'The source and the documentation are on <A HREF="https://github.com/eric-cgn/eup">GitHub</A>.'


def vkey(v):
    return [int(p) for p in v.split('.')]


def releases(download):
    """[(version, [(file name, size)])], newest first"""
    found = {}
    for f in os.listdir(download):
        m = re.match(r'(?:EUP|Installer-Shell|eup)-([0-9.]+)\.(image|hqx|bin|tar\.gz|zip)$', f)
        if m:
            found.setdefault(m.group(1), {})[f] = os.path.getsize(os.path.join(download, f))
    out = [(v, [(pat % v, files[pat % v]) for pat, _ in KINDS if pat % v in files]) for v, files in found.items()]
    return sorted(out, key=lambda kv: vkey(kv[0]), reverse=True)


def part_number():
    '''The release disk's part number, from the second line of disk/Read Me'''
    m = re.search(r'^Part No\. (#\S+)', open(os.path.join(top, 'disk', 'Read Me'), encoding='utf-8').read(), re.M)
    return m.group(1) if m else None


def links(v, files, newest):
    what = dict((pat % v, w) for pat, w in KINDS)
    if newest and part_number():
        what['EUP-%s.image' % v] = 'EUP Program Disk %s, disk image' % part_number()
    return ['<A HREF="download/%s">%s</A> (%s, %dK)' % (f, f, what[f], (size + 1023) // 1024) for f, size in files]


def inline(text):
    '''A line of CHANGES.md as HTML: `code` in TT'''
    return re.sub(r'`([^`]*)`', r'<TT>\1</TT>', html.escape(text, quote=False))


def changes():
    '''CHANGES.md as [(version, [lines])], newest first'''
    out = []
    for line in open(os.path.join(top, 'CHANGES.md'), encoding='utf-8'):
        line = line.rstrip()
        if line.startswith('## '):
            out.append((line[3:].strip(), []))
        elif out and line.startswith('- '):
            out[-1][1].append(line[2:])
        elif out and line.startswith('  ') and out[-1][1]:
            out[-1][1][-1] += ' ' + line.strip()
        elif out and line:
            out[-1][1].append(line)
    return out


def write(path, lines):
    open(path, 'w', encoding='latin-1', errors='xmlcharrefreplace').write('\n'.join(lines) + '\n')


def site(out):
    rel = releases(os.path.join(out, 'download'))[:SHOWN]
    log = dict(changes())
    p = ['<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">',
         '<HTML><HEAD><TITLE>EUP</TITLE></HEAD><BODY>',
         '<H1>EUP</H1>',
         '<P>' + INTRO,
         '<P>' + FROM,
         '<P><B>System Requirements:</B>',
         '<UL>' + ''.join('<LI>' + r for r in REQUIREMENTS) + '</UL>']
    if rel:
        v, files = rel[0]
        p.append('<H2>Download EUP %s</H2>' % v)
        p.append('<UL>' + ''.join('<LI>' + l for l in links(v, files, True)) + '</UL>')
        p.append('<P>' + WHICH)
        if log.get(v):
            p.append('<P><B>New in %s:</B>' % v)
            p.append('<UL>' + ''.join('<LI>' + inline(c) for c in log[v]) + '</UL>')
        if len(rel) > 1:
            p.append('<H2>Earlier versions</H2>')
            p.append('<UL>' + ''.join('<LI>%s: %s' % (v, ', '.join(links(v, f, False))) for v, f in rel[1:]) + '</UL>')
    p.append('<P>' + SOURCE)
    p.append('<P><A HREF="changes.html">Change log</A>')
    p.append('</BODY></HTML>')
    write(os.path.join(out, 'index.html'), p)

    c = ['<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">',
         '<HTML><HEAD><TITLE>EUP change log</TITLE></HEAD><BODY>',
         '<H1>EUP change log</H1>']
    for v, items in changes():
        c.append('<H3>%s</H3>' % html.escape(v))
        c.append('<UL>' + ''.join('<LI>' + inline(i) for i in items) + '</UL>')
    c.append('<P><A HREF="index.html">EUP</A>')
    c.append('</BODY></HTML>')
    write(os.path.join(out, 'changes.html'), c)

    open(os.path.join(out, 'CNAME'), 'w').write(DOMAIN + '\n')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    site(sys.argv[1])
