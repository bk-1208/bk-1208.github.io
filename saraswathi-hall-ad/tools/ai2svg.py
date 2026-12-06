"""Minimal converter for Illustrator native (AI5+ PostScript) path data -> SVG.
Handles m/l/L/c/C/v/V/y/Y path ops, f/F/s/S/b/B/n/N painting, Xa/XA RGB colours,
compound paths (*u/*U), fill rule (XR), line width (w) and layers. Gradients and clips are ignored."""
import sys, re

def conv(text, out_prefix):
    lines = text.split('\r')
    layers = []          # (name, [svg elements])
    cur = None
    fill = '#000'; stroke = '#000'; lw = 1; rule = 0
    path = []            # current path segments
    compound = None      # list of path strings while inside *u
    compound_paint = None
    skip = 0             # inside non-printing / data blocks
    def fmt(x, y): return f'{float(x):.2f},{-float(y):.2f}'
    for raw in lines:
        l = raw.strip()
        if not l: continue
        if l.startswith('%AI5_Begin_NonPrinting'): skip += 1; continue
        if l.startswith('%AI5_End_NonPrinting'): skip = max(0, skip - 1); continue
        if skip: continue
        if l.startswith('%AI5_BeginLayer'):
            cur = ['layer', []]; layers.append(cur); continue
        if l.endswith(' Ln') and cur is not None and cur[0] == 'layer':
            cur[0] = l[:-3].strip('() '); continue
        if l.startswith('%'): continue
        p = l.split()
        op = p[-1]; a = p[:-1]
        try:
            if op == 'Xa' and len(a) == 7:
                r, g, b = (float(v) for v in a[4:7]); fill = '#%02x%02x%02x' % (round(r*255), round(g*255), round(b*255))
            elif op == 'XA' and len(a) == 7:
                r, g, b = (float(v) for v in a[4:7]); stroke = '#%02x%02x%02x' % (round(r*255), round(g*255), round(b*255))
            elif op == 'w' and len(a) == 1: lw = float(a[0])
            elif op == 'XR' and len(a) == 1: rule = int(a[0])
            elif op == 'm' and len(a) == 2: path.append('M' + fmt(*a))
            elif op in ('l', 'L') and len(a) == 2: path.append('L' + fmt(*a))
            elif op in ('c', 'C') and len(a) == 6: path.append('C' + fmt(a[0], a[1]) + ' ' + fmt(a[2], a[3]) + ' ' + fmt(a[4], a[5]))
            elif op in ('v', 'V') and len(a) == 4:
                # first control point = current point
                last = path[-1].split()[-1].lstrip('MLC') if path else '0,0'
                path.append('C' + last + ' ' + fmt(a[0], a[1]) + ' ' + fmt(a[2], a[3]))
            elif op in ('y', 'Y') and len(a) == 4: path.append('C' + fmt(a[0], a[1]) + ' ' + fmt(a[2], a[3]) + ' ' + fmt(a[2], a[3]))
            elif op == '*u': compound = []; compound_paint = None
            elif op == '*U':
                if compound and compound_paint and cur is not None:
                    cur[1].append(svgpath(' '.join(compound), compound_paint, fill, stroke, lw, rule))
                compound = None
            elif op in ('f', 'F', 's', 'S', 'b', 'B', 'n', 'N') and not a:
                d = ''.join(path)
                if op in ('f', 's', 'b', 'n'): d += 'Z'
                path = []
                if not d: continue
                if compound is not None:
                    compound.append(d); compound_paint = compound_paint or op
                elif cur is not None and op not in ('n', 'N'):
                    cur[1].append(svgpath(d, op, fill, stroke, lw, rule))
        except ValueError:
            pass
    return layers

def svgpath(d, op, fill, stroke, lw, rule):
    f = fill if op in ('f', 'F', 'b', 'B') else 'none'
    s = stroke if op in ('s', 'S', 'b', 'B') else 'none'
    extra = f' stroke="{s}" stroke-width="{lw}"' if s != 'none' else ''
    fr = ' fill-rule="evenodd"' if rule else ''
    return f'<path d="{d}" fill="{f}"{extra}{fr}/>'

if __name__ == '__main__':
    text = open(sys.argv[1], 'rb').read().decode('latin-1')
    layers = conv(text, sys.argv[2])
    vb = sys.argv[3] if len(sys.argv) > 3 else '530.47 0 750 500'
    for i, (name, els) in enumerate(layers):
        print(i, name, len(els))
    body = ''.join(f'<g id="L{i}" data-name="{n}">' + ''.join(e) + '</g>' for i, (n, e) in enumerate(layers))
    open(sys.argv[2] + '-all.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{body}</svg>')
    for i, (n, e) in enumerate(layers):
        open(f'{sys.argv[2]}-L{i}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{"".join(e)}</svg>')
