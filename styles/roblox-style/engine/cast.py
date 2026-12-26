"""The characters: original toy-block people built from a short description (skin, hair, clothes, extras).

    character('nico', skin='#d99a6c', hair=('messy', '#3a2219'), top=('hoodie', '#f58a1f', '#fff1cf'), legs='#34568f', shoes='#e9e6e0')

Six straight blocks (head, torso, two arms, two legs) that only turn at the neck, the shoulders and the hips. The clothes are
painted on the blocks and the face is a simple drawing. Everything is generated: no files, no borrowed clothes, hair or faces.
"""
import math

import bpy

from kit import arc, ball, box, empty, flat, mat, obj, oval, paint, rng, tube

CAST = {}
U = 0.38                                             # the side of an arm or a leg: everything is measured with it
HIP = 2 * U                                          # how high the hips are: the legs are one piece
ARM = 1.5 * U                                        # from the shoulder to the hand
A, B, C = 0.255, 0.24, 0.24                          # half the width, depth and height of the head
HEAD_W, HEAD_D, HEAD_H = 2 * A, 2 * B, 2 * C


def character(name, **spec):
    """Adds a character (or changes one that ships with the style). See the keys in Body."""
    CAST[name] = {**CAST.get(name, {}), **spec}
    return name


# the hero of the user's stories: the narrator is always him, unless they ask for somebody else
character('sirius', skin='#e2b78a', hair=('shaggy', '#4b352c'), top=('racer', '#d90f0f', '#8b8b8b'), legs='#d90f0f', shoes='#0e0e11',
          brows='#33231d', extra=['sirius'])
# the town's people
character('nico', skin='#dc9f72', hair=('messy', '#3b2318'), top=('hoodie', '#f2801c', '#fff1cf'), legs='#2f5288', shoes='#e2453c')
character('lola', skin='#f6cda8', hair=('bob', '#7d3fc0'), top=('overall', '#fbf3e2', '#e0446c'), legs='#e0446c', shoes='#4a2d6b', lashes=True)
character('beto', skin='#f0c096', hair=('sides', '#b9b4ae'), top=('suit', '#26332f', '#f6efe0'), legs='#26332f', shoes='#17120f', extra=['tophat', 'mustache', 'sash'])
character('rosa', skin='#a9683f', hair=('bun', '#8d8580'), top=('apron', '#3fa3b8', '#fffaf0'), legs='#37606e', shoes='#c6533d', lashes=True)
character('teo', skin='#f8d5b2', hair=('spikes', '#d9622b'), top=('stripes', '#2f9a50', '#eaf6d8'), legs='#5b4a3a', shoes='#2f3640', extra=['glasses'], freckles=True, height=0.86)
character('maya', skin='#7c4a2f', hair=('puffs', '#20161a'), top=('dress', '#ffc928', '#ff7a59'), legs='#7c4a2f', shoes='#ff7a59', lashes=True, freckles=True, glossy=True, height=0.82)
character('gus', skin='#e8b48c', hair=('flat', '#5c3b28'), top=('vest', '#c9d8e4', '#b0372f'), legs='#46505c', shoes='#6b4226', extra=['beard', 'beanie'], height=1.05)
character('ines', skin='#f5c9a0', hair=('long', '#e0ab45'), top=('jacket', '#f7f2ea', '#2f62c9'), legs='#2c3350', shoes='#d94f4f', lashes=True)

FACES = {
    # eyes: solid black ovals: dot, round (bigger, wide open), shine (big, with a shine), half (under a flat lid), mad / down (cut by a slanted lid),
    #   cry (with tears), shy (with blushing cheeks); and arcs: shut, joy, wink (one eye). With whites=True, round and half are white with a pupil
    # pupil: the size of the pupil, or of the whole eye when it's round. mouth: one of the mouths in _face
    # brow: None or (height, tilt; + = angry, - = worried), and two more numbers if the other eyebrow is different
    'calm':      dict(eyes='dot', mouth='smile'),
    'happy':     dict(eyes='dot', mouth='grin'),
    'laugh':     dict(eyes='joy', mouth='grin'),
    'sly':       dict(eyes='half', pupil=1.0, brow=(-0.004, 12, 0.03, -4), mouth='smirk'),
    'surprise':  dict(eyes='round', pupil=0.85, brow=(0.03, -6), mouth='o'),
    'scared':    dict(eyes='round', pupil=0.5, brow=(0.02, -20), mouth='scream'),
    'worried':   dict(eyes='dot', pupil=0.95, brow=(0.008, -18), mouth='wavy'),
    'sad':       dict(eyes='down', pupil=1.15, brow=(0.012, -20), mouth='frown'),
    'angry':     dict(eyes='mad', pupil=0.9, brow=(0.0, 20), mouth='teeth'),
    'bored':     dict(eyes='half', pupil=1.0, mouth='line'),
    'sleepy':    dict(eyes='shut', mouth='line'),
    'excited':   dict(eyes='shine', brow=(0.034, -4), mouth='grin'),
    'proud':     dict(eyes='shut', brow=(0.012, -4), mouth='smile'),
    'wink':      dict(eyes='wink', mouth='smirk'),
    'cheeky':    dict(eyes='wink', mouth='tongue'),
    'shy':       dict(eyes='shy', brow=(0.012, -14), mouth='small'),
    'pleading':  dict(eyes='shine', brow=(0.03, -20), mouth='pout'),
    'crying':    dict(eyes='cry', brow=(0.012, -22), mouth='wail'),
    'nervous':   dict(eyes='dot', brow=(0.012, -16), mouth='grimace'),
    'confused':  dict(eyes='dot', brow=(-0.012, 8, 0.03, -8), mouth='crooked'),
    'disgusted': dict(eyes='half', brow=(0.0, 12, 0.012, 4), mouth='yuck'),
    'furious':   dict(eyes='mad', brow=(-0.004, 26), mouth='zigzag'),
    'evil':      dict(eyes='mad', brow=(0.0, 22), mouth='toothy'),
    'whistle':   dict(eyes='dot', brow=(0.016, 0), mouth='whistle'),
}


# ---------------------------------------------------------------------- the head and what follows its shape
def on_head(az, polar, off=0.0):
    """A point on the head: az 0 = the face, 90 = the character's left, 180 = the back; polar 0 = the crown, 180 = the chin."""
    a, p = math.radians(az), math.radians(polar)
    x, y, z = math.sin(p) * math.sin(a), -math.sin(p) * math.cos(a), math.cos(p)
    r = (abs(x / (A + off)) ** 4 + abs(y / (B + off)) ** 4 + abs(z / (C + off)) ** 4) ** -0.25
    return x * r, y * r, z * r + C


def _mesh(name, verts, faces, smooth):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    return me


def shell(m, parent, ends, off=0.0, start=0.0, n=48, rings=14, name='shell'):
    """The head's surface from the crown (or from the polar angle start) down to the height ends(az). It makes the head, hair and hats."""
    v, f = [], []
    for i in range(n):
        az = 360 * i / n
        low = ends(az)
        last = start
        while last < 180 and on_head(az, last + 1, off)[2] > low:
            last += 1
        v += [on_head(az, start + (last - start) * k / rings, off) for k in range(rings + 1)]
    for i in range(n):
        for k in range(rings):
            a, b = i * (rings + 1) + k, ((i + 1) % n) * (rings + 1) + k
            f.append((a, a + 1, b + 1, b))
    return obj(_mesh(name, v, f, True), m, parent)


def locks(colors, parent, ends, seed, n=26, width=0.13, thick=0.045, off=0.03, flick=0.03, rough=0.04, layers=2):
    """Hair made of pointed locks that fall from the crown to the height ends(az). flick: how much the tips open."""
    r = rng('hair', seed)
    sets = {c: ([], []) for c in colors}
    for layer in range(layers):
        for i in range(n):
            az = 360 * (i + 0.5 * layer + r.uniform(-0.25, 0.25)) / n
            low = ends(az) + r.uniform(-rough, rough) + layer * 0.07
            o = off + 0.022 * layer + r.uniform(0, 0.012)
            path = []
            for q in range(8 + int(r.uniform(0, 14)), 92, 4):
                p = on_head(az + 5 * math.sin(q * 0.05 + i), q, o)
                if p[2] < low:
                    break
                path.append(p)
            while path and path[-1][2] - 0.05 > low:                       # below the widest part it hangs, in front of or behind the shoulders
                x, y, z = path[-1]
                z -= 0.05
                if z < 0.05:
                    y = min(y, -U / 2 - 0.03) if math.cos(math.radians(az)) > 0.35 else max(y, U / 2 + 0.035)
                path.append((x * 0.995, y, z))
            m = len(path)
            if m < 3:
                continue
            v, f = sets[colors[(i + layer) % len(colors)]]
            side = (math.cos(math.radians(az)), math.sin(math.radians(az)))
            out = (math.sin(math.radians(az)), -math.cos(math.radians(az)))
            w = width * r.uniform(0.8, 1.2)
            base = len(v)
            for k, (x, y, z) in enumerate(path):
                u = k / (m - 1)
                a = w / 2 * min(1, 0.35 + 2.2 * u) * (1 - u ** 4) + 0.002
                t = thick * (1 - 0.7 * u ** 3)
                g = flick * u ** 3
                x, y = x + out[0] * g, y + out[1] * g
                up = t * max(0, 1 - 2.4 * u)                          # on top of the head "outwards" is up
                v += [(x - side[0] * a, y - side[1] * a, z), (x + out[0] * t, y + out[1] * t, z + up), (x + side[0] * a, y + side[1] * a, z), (x - out[0] * 0.02, y - out[1] * 0.02, z)]
            for k in range(m - 1):
                for j in range(4):
                    a, b = base + k * 4 + j, base + k * 4 + (j + 1) % 4
                    f.append((a, a + 4, b + 4, b))
            f += [(base + 3, base + 2, base + 1, base), tuple(base + (m - 1) * 4 + j for j in range(4))]
    for c, (v, f) in sets.items():
        obj(_mesh('locks', v, f, False), mat(c, 0.6), parent)


def shade(c, k):
    """The same color, darker (k < 1) or lighter (k > 1)."""
    v = [int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(x * k))) for x in v)


def stroke(fn, w, thick, n=24):
    """The outline of a line w wide that follows the height fn(u), u from -1 to 1, with round ends."""
    mid = [(w / 2 * (2 * i / n - 1), fn(2 * i / n - 1)) for i in range(n + 1)]
    up, dn = [], []
    for i, (x, z) in enumerate(mid):
        a, b = mid[max(0, i - 1)], mid[min(n, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = thick / 2 * math.sqrt(max(0.12, 1 - abs(2 * i / n - 1) ** 8)) / math.hypot(dx, dz)
        up.append((x - dz * t, z + dx * t))
        dn.append((x + dz * t, z - dx * t))
    return dn + up[::-1]


def crescent(w, high, low, n=24):
    """An open smile: its corners at height 0, its upper edge falls to -high in the middle and its lower edge to -low."""
    u = [2 * i / n - 1 for i in range(n + 1)]
    return [(w / 2 * q, -low * (1 - abs(q) ** 2.6)) for q in u] + [(w / 2 * q, -high * (1 - q * q)) for q in u[-2:0:-1]]


def lidded(w, h, top, slope):
    """An oval without what is above the line z = top + slope * x (an eyelid)."""
    pts, out = oval(w, h, n=40), []
    d = [z - top - slope * x for x, z in pts]
    for i, (x, z) in enumerate(pts):
        j = (i + 1) % len(pts)
        if d[i] <= 0:
            out.append((x, z))
        if (d[i] <= 0) != (d[j] <= 0):
            k = d[i] / (d[i] - d[j])
            out.append((x + (pts[j][0] - x) * k, z + (pts[j][1] - z) * k))
    return out


def line(front, side, back):
    """Where the hair ends around the head: heights in front, at the ears and behind."""
    marks = [(0, front), (48, front), (72, side), (115, side), (150, back), (180, back)]

    def at(az):
        d = abs((az + 180) % 360 - 180)
        for (a, x), (b, y) in zip(marks, marks[1:]):
            if d <= b:
                return x + (y - x) * (d - a) / (b - a)
        return back
    return at


class Body:
    """The objects of one character. Actor (actor.py) moves the joints in J and calls face()."""

    def __init__(self, name, spec, uid):
        self.name, self.spec = name, spec
        s = spec
        self.root = empty('A_%s' % uid)
        self.size = s.get('height', 1.0)
        J = self.J = {}
        skin = s['skin']
        kind, c1, c2 = (*s['top'], '#ffffff')[:3]
        legs, shoes = s['legs'], s['shoes']
        J['body'] = empty('body', self.root)                       # bounces, leans and squashes
        J['hips'] = empty('hips', J['body'], (0, 0, HIP))
        sole = '#f7f4ee' if shoes.lower() != '#f7f4ee' else '#b9b4ae'
        bare = kind == 'dress'
        leg = [(0, sole, 0), (0.06, shoes, 1), (0.2, '#fbf7ee' if bare else shade(legs, 0.72), 1), (0.34 if bare else 0.235, legs, 0 if bare else 1)]
        if bare:
            leg.append((0.8, c1, 1))
        if kind == 'racer':                                         # high black boots
            sole = '#26262c'
            leg = [(0, sole, 0), (0.07, shoes, 1), (0.43, shade(legs, 0.7), 1), (0.46, legs, 1)]
        for side, k in ((1, 'l'), (-1, 'r')):                      # facing -Y, the character's left hand is at +X
            hip = J['hip_' + k] = empty('hip', J['hips'], (side * U / 2, 0, 0))
            box((U - 0.006, U - 0.004, HIP), paint(leg, HIP), hip, (0, 0, -HIP / 2), r=0.02)
            f = -U / 2 - 0.002
            flat(oval(0.27, 0.15, a0=0, a1=180), sole, hip, (0, f, -HIP + 0.045))                       # the toe of the shoe
            for i in range(2):
                flat([(-0.07, 0), (0.07, 0), (0.07, 0.013), (-0.07, 0.013)], sole, hip, (0, f - 0.001, -HIP + 0.128 + i * 0.022))
            if kind == 'racer':                                      # laces, and the stripe inside the leg
                for i in range(4):
                    for tilt in (-24, 24):
                        flat([(-0.065, -0.006), (0.065, -0.006), (0.065, 0.006), (-0.065, 0.006)], '#3d3d45', hip, (0, f - 0.002, -HIP + 0.17 + i * 0.045), (0, tilt, 0))
                flat([(-0.007, 0), (0.007, 0), (0.007, 0.4), (-0.007, 0.4)], c2, hip, (-side * 0.15, f, -0.41))
            elif not bare and kind not in ('suit', 'overall'):                                              # seam and pocket of the trousers
                flat([(-0.004, 0), (0.004, 0), (0.004, 0.5), (-0.004, 0.5)], shade(legs, 1.35), hip, (side * 0.165, f, -0.53))
                flat(arc(0.13, 0.05, 0.009), shade(legs, 1.35), hip, (side * 0.11, f, -0.1), (0, side * 24, 0))
        t = J['waist'] = empty('waist', J['hips'], (0, 0, 0))
        self._clothes(t, kind, c1, c2, skin, legs)
        sleeve = c2 if kind == 'jacket' else c1
        if kind in ('tee', 'stripes', 'overall', 'dress'):          # short sleeves
            arm = [(0, skin, 0), (0.52, shade(sleeve, 0.8), 1), (0.55, sleeve, 1)]
        else:
            arm = [(0, skin, 0), (0.14, c2 if kind == 'suit' else shade(sleeve, 0.78), 1), (0.2, sleeve, 1)]
        if kind == 'stripes':
            arm += [(0.66, c2, 1), (0.77, sleeve, 1), (0.88, c2, 1)]
        if kind == 'racer':                                         # black gloves and a grey stripe
            arm = [(0, '#0e0e11', 1), (0.15, sleeve, 1), (0.215, c2, 1), (0.275, sleeve, 1)]
        for side, k in ((1, 'l'), (-1, 'r')):
            sh = J['sh_' + k] = empty('shoulder', t, (side * 1.5 * U, 0, 1.5 * U))
            box((U - 0.006, U - 0.004, 2 * U), paint(arm, 2 * U), sh, (0, 0, -U / 2), r=0.02)
            J['hand_' + k] = empty('hand', sh, (0, 0, -ARM))
        h = J['head'] = empty('head', t, (0, 0, 2 * U))
        shell(mat(skin, 0.6), h, lambda az: -1, rings=26, name='head')
        self._hair(h, *s['hair'])
        self._face(h, s)
        for e in s.get('extra', []):
            if e in EXTRAS:
                EXTRAS[e](self, h, t)
            else:
                raise ValueError('unknown extra %r for %s (there are: %s)' % (e, name, ', '.join(EXTRAS)))
        for o in h.children_recursive:                              # hair and hats don't darken the face
            o.visible_shadow = o.name.startswith('head')

    # ------------------------------------------------------------------ clothes: painted on the torso (0.76 wide and tall, 0.38 deep)
    def _clothes(self, t, kind, a, b, skin, legs):
        w = h = 2 * U
        y = [-U / 2 - 0.002]

        def draw(pts, c, x=0.0, z=0.0, turn=0.0):                   # each drawing goes a hair in front of the last one
            y[0] -= 0.0007
            return flat(pts, mat(c, 0.85), t, (x, y[0], z), (0, turn, 0))
        rect = lambda p, q: [(-p / 2, -q / 2), (p / 2, -q / 2), (p / 2, q / 2), (-p / 2, q / 2)]
        torso = lambda bands: box((w, U, h), paint(bands, h), t, (0, 0, h / 2), r=0.02)
        dark, lite = shade(a, 0.72), shade(a, 1.14)
        neck = lambda c=skin, d=0.15: draw(oval(0.3, d, a0=180, a1=360), c, 0, h - 0.012)
        if kind == 'hoodie':
            torso([(0, dark, 1), (0.075, a, 1)])
            draw([(-0.2, 0), (0.2, 0), (0.2, 0.07), (0.13, 0.2), (-0.13, 0.2), (-0.2, 0.07)], dark, 0, 0.085)
            draw([(-0.188, 0.01), (0.188, 0.01), (0.188, 0.068), (0.124, 0.19), (-0.124, 0.19), (-0.188, 0.068)], lite, 0, 0.085)
            draw(oval(0.42, 0.25, a0=180, a1=360), dark, 0, h - 0.012)
            draw(oval(0.3, 0.16, a0=180, a1=360), b, 0, h - 0.012)
            for x in (-0.085, 0.085):
                draw(rect(0.02, 0.2), b, x, h - 0.2)
                draw(rect(0.028, 0.03), shade(b, 0.7), x, h - 0.3)
            box((0.62, 0.1, 0.2), mat(dark, 0.9), t, (0, U / 2 + 0.02, h - 0.1), r=0.045)
        elif kind == 'stripes':
            torso([(0, a, 1)] + [(0.1 + 0.11 * i, b if i % 2 == 0 else a, 1) for i in range(8)])
            neck()
        elif kind == 'overall':
            torso([(0, b, 1), (0.3, a, 1)])
            neck()
            draw(rect(0.46, 0.33), b, 0, 0.37)
            for x in (-0.19, 0.19):
                draw(rect(0.08, 0.3), b, x, h - 0.15)
                draw(oval(0.055, 0.055), '#ffd257', x, 0.49)
            draw(rect(0.22, 0.15), shade(b, 0.74), 0, 0.37)
            draw(rect(0.2, 0.13), shade(b, 1.1), 0, 0.368)
        elif kind == 'suit':
            torso([(0, a, 1)])
            draw([(0, 0), (0.17, 0.43), (-0.17, 0.43)], b, 0, h - 0.44)
            draw([(0, 0), (0.045, 0.07), (0.025, 0.31), (-0.025, 0.31), (-0.045, 0.07)], '#b5302c', 0, h - 0.38)
            for x in (-1, 1):
                draw([(0, 0), (x * 0.17, 0.43), (x * 0.25, 0.4), (x * 0.2, 0.26), (x * 0.24, 0.22)], shade(a, 1.5), 0, h - 0.44)
            for i in range(2):
                draw(oval(0.035, 0.035), '#ffd257', 0, 0.24 - i * 0.12)
        elif kind == 'racer':
            torso([(0, a, 1), (0.2, shade(a, 0.7), 1), (0.215, a, 1)])
            neck('#0e0e11', 0.17)
            draw(rect(0.01, h - 0.1), shade(a, 0.55), 0, h / 2 - 0.05)
            box((w - 0.03, 0.012, 0.27), mat('#4f8683', 0.85), t, (0, U / 2 + 0.003, h - 0.145), r=0.004)   # the panel on the back
        elif kind == 'apron':
            torso([(0, a, 1)])
            neck()
            draw(rect(0.5, 0.56), shade(b, 0.86), 0, 0.28)
            draw(rect(0.48, 0.55), b, 0, 0.28)
            for x in (-0.19, 0.19):
                draw(rect(0.06, 0.22), b, x, h - 0.11)
            draw(rect(0.26, 0.15), shade(b, 0.8), 0, 0.2)
            draw(rect(0.24, 0.13), '#ffffff', 0, 0.2)
        elif kind == 'dress':
            torso([(0, a, 1), (0.2, b, 1), (0.28, a, 1)])
            neck()
            for x, z in ((-0.26, 0.5), (-0.1, 0.42), (0.1, 0.5), (0.27, 0.4), (-0.25, 0.31), (0.05, 0.3), (-0.2, 0.08), (0.02, 0.06), (0.24, 0.09)):
                draw(oval(0.06, 0.06), b, x, z)
        elif kind in ('vest', 'jacket'):
            torso([(0, shade(b, 0.8), 1), (0.07, b, 1)])
            draw(rect(0.24, h - 0.02), a, 0, h / 2)
            draw(oval(0.22, 0.12, a0=180, a1=360), skin, 0, h - 0.012)
            for x in (-1, 1):
                draw([(x * 0.11, 0), (x * 0.25, 0), (x * 0.11, -0.22)], shade(b, 1.22), 0, h - 0.012)
                draw(rect(0.012, h - 0.04), shade(b, 0.65), x * 0.125, h / 2)
                draw(rect(0.15, 0.018), shade(b, 0.6), x * 0.25, 0.23, x * -14)
        else:
            torso([(0, a, 1)])                                       # 'tee': plain, with a band across the chest
            neck()
            draw(rect(w - 0.04, 0.1), b, 0, 0.42)

    # ------------------------------------------------------------------ hair
    def _hair(self, h, kind, c):
        tones = [c, shade(c, 0.82), shade(c, 1.16)]
        cap = lambda e, off=0.022: shell(mat(shade(c, 0.75), 0.8), h, lambda az: e(az) + 0.05, off)
        if kind == 'shaggy':                                        # a full mop with the tips open. In front it stops above the eyebrows
            e = line(0.4, 0.17, 0.09)
            cap(e)
            locks(tones, h, e, self.name, n=22, width=0.16, thick=0.06, flick=0.055, rough=0.045, layers=3)
            return
        hat = {'beanie', 'tophat', 'cap'} & set(self.spec.get('extra', []))
        if kind in ('messy', 'spikes', 'bob', 'long', 'flat', 'bun', 'puffs', 'curls'):
            e = {'messy': line(0.36, 0.22, 0.1), 'spikes': line(0.41, 0.28, 0.16), 'bob': line(0.365, 0.03, 0.0), 'long': line(0.375, -0.02, -0.42),
                 'flat': line(0.385, 0.27, 0.13), 'bun': line(0.385, 0.26, 0.12), 'puffs': line(0.425, 0.27, 0.14), 'curls': line(0.38, 0.22, 0.1)}[kind]
            cap(e)
        if hat and kind in ('messy', 'spikes', 'flat', 'curls'):
            locks(tones, h, e, self.name, off=0.012, thick=0.02, layers=1, rough=0.03)
        elif kind == 'messy':
            locks(tones, h, e, self.name, n=22, width=0.15, thick=0.06, flick=0.06, rough=0.05, layers=3)
        elif kind == 'spikes':
            locks(tones, h, e, self.name, n=17, width=0.17, thick=0.07, flick=0.13, rough=0.04, layers=3)
        elif kind == 'bob':
            locks(tones, h, e, self.name, n=30, width=0.12, flick=-0.01, rough=0.015)
        elif kind == 'long':
            locks(tones, h, e, self.name, n=32, width=0.12, flick=0.01, rough=0.04)
        elif kind in ('flat', 'bun', 'puffs'):
            locks(tones, h, e, self.name, n=30, width=0.1, thick=0.028, off=0.016, flick=0.0, rough=0.02)
            r = rng('tuft', self.name)
            spots = {'bun': [(0, 0.06, HEAD_H + 0.11)], 'puffs': [(-0.25, 0.04, HEAD_H + 0.05), (0.25, 0.04, HEAD_H + 0.05)]}.get(kind, [])
            for x, y, z in spots:
                for i in range(16):
                    a, q = i * 2.4, math.acos(1 - 2 * (i + 0.5) / 16)
                    box((0.11, 0.11, 0.11), tones[i % 3], h, (x + 0.085 * math.sin(q) * math.cos(a), y + 0.085 * math.sin(q) * math.sin(a), z + 0.08 * math.cos(q)),
                        (r.uniform(0, 90), r.uniform(0, 90), 0), r=0.025)
        elif kind == 'curls':
            r = rng('curls', self.name)
            for q, n in ((8, 4), (32, 10), (52, 16), (70, 20), (86, 22), (100, 22), (114, 22)):
                for i in range(n):
                    az = 360 * (i + r.random() * 0.5) / n
                    p = on_head(az, q, 0.045)
                    if p[2] > e(az):
                        box((0.1, 0.1, 0.1), tones[(i + q) % 3], h, p, (r.uniform(0, 90), r.uniform(0, 90), r.uniform(0, 90)), r=0.026)
        elif kind == 'sides':
            shell(mat(c, 0.8), h, lambda az: 0.2 if 62 < az < 298 else 0.37, 0.016, start=52)
        elif kind != 'none':
            raise ValueError('unknown hair %r' % kind)

    # ------------------------------------------------------------------ face: a drawing that changes all at once
    def _face(self, h, s):
        F = self.F = empty('face', h, (0, -B - 0.003, 0))
        ink, white = mat('#15110f', 0.6), mat('#ffffff', 0.5)
        whites = self.whites = s.get('whites', False)
        kinds = ('dot', 'round', 'shine', 'half', 'mad', 'down', 'cry', 'shy', 'wink', 'shut', 'joy')
        self.eyes, self.pupils, self.brows = {k: [] for k in kinds}, [], []
        for x in (0.082, -0.082):
            o = math.copysign(1, x)

            def eye(kind, lash=None):
                e = empty('eye_' + kind, F, (x, 0, 0.268))
                self.eyes[kind].append(e)
                if s.get('lashes') and lash:
                    for i in (0, 1):
                        flat([(-0.007, 0), (0.007, 0), (0, 0.04)], ink, e, (o * (lash[0] + i * 0.012), 0.0004, lash[1] - i * 0.016), (0, o * (34 + 24 * i), 0))
                return e
            self.solid_eye(eye('dot', (0.014, 0.04)), 0.06, 0.118)
            self.solid_eye(eye('shine', (0.02, 0.05)), 0.084, 0.15, glossy=True)
            if whites:
                for kind, a0 in (('round', 0), ('half', 180)):
                    e = eye(kind, (0.038, 0.012 if a0 else 0.062))
                    flat(oval(0.158, 0.158, a0=a0, a1=360), ink, e, (0, 0, 0.018 if a0 else 0))
                    flat(oval(0.134, 0.134, a0=a0, a1=360), white, e, (0, -0.0012, 0.01 if a0 else 0))
                    if a0:
                        flat([(-0.086, 0), (0.086, 0), (0.086, 0.016), (-0.086, 0.016)], ink, e, (0, -0.0036, 0.006))
                    p = flat(oval(0.05, 0.05), ink, e, (0, -0.0024, 0))
                    self.pupils.append((p, -0.024 if a0 else 0.0, kind))
            else:
                self.solid_eye(eye('round', (0.018, 0.05)), 0.078, 0.148)
                e = eye('half', (0.026, 0.01))
                self.solid_eye(e, 0.066, 0.118, lid=(0.012, 0))
                flat([(-0.042, 0), (0.042, 0), (0.042, 0.014), (-0.042, 0.014)], ink, e, (0, -0.001, 0.008))
            self.solid_eye(eye('mad', (0.026, 0.016)), 0.066, 0.118, lid=(0.02, o * 0.45))
            self.solid_eye(eye('down', (0.024, 0.002)), 0.066, 0.118, lid=(0.022, o * -0.45))
            e = eye('cry', (0.024, 0.002))
            self.solid_eye(e, 0.066, 0.118, lid=(0.022, o * -0.45))
            blue, pale = mat('#4fb4f0', 0.4), mat('#c4e9ff', 0.4)
            flat([(-0.017, 0), (0.017, 0)] + [(a, b - 0.13) for a, b in oval(0.046, 0.05, a0=0, a1=-180)], blue, e, (o * 0.034, -0.002, -0.03))
            flat(oval(0.009, 0.05), pale, e, (o * 0.034 - 0.009, -0.003, -0.119))
            e = eye('shy', (0.014, 0.04))
            self.solid_eye(e, 0.06, 0.118)
            for i in range(3):                                      # blushing cheeks
                flat(oval(0.011, 0.046, n=14), mat('#f0607a', 0.7), e, (o * 0.045 + (i - 1) * 0.022, 0, -0.106), (0, 24, 0))
            e = eye('wink', (0.014, 0.04) if o < 0 else None)
            if o < 0:
                self.solid_eye(e, 0.06, 0.118)
            else:
                flat(arc(0.105, -0.04, 0.02), ink, e)
            flat(arc(0.1, 0.03, 0.019), ink, eye('shut', (0.036, -0.004)))
            flat(arc(0.105, -0.055, 0.02), ink, eye('joy'))
            brow = [(-0.056, -0.012), (0.0, -0.002), (0.056, -0.008), (0.05, 0.002), (0.0, 0.014), (-0.056, 0.012)]     # thick by the nose, thin outside
            b = flat([(o * a, z) for a, z in brow], mat(s.get('brows', '#15110f'), 0.6), F, (x, -0.003, 0.365))
            self.brows.append((b, o))
        if s.get('freckles'):                                       # three dots on each cheek, following the curve of the head
            skin = mat(shade(s['skin'], 0.45), 0.7)
            front = lambda x, z: -B * (1 - (x / A) ** 4 - ((z - C) / C) ** 4) ** 0.25
            for x, z in ((0.137, 0.166), (0.17, 0.146), (0.14, 0.126)):
                turn = math.degrees(math.atan2(front(x + 0.005, z) - front(x - 0.005, z), 0.01))
                for side in (1, -1):
                    flat(oval(0.019, 0.019, n=14), skin, h, (side * x, front(x, z) - 0.004, z), (0, 0, side * turn), name='freckle')
        m = self.mouths = {}
        red, tongue = mat('#6b1a1f', 0.6), mat('#e8626c', 0.6)

        def mouth(name, *parts):
            e = empty('mouth_' + name, F, (0, 0, 0.125))
            for i, (pts, c, dx, dz) in enumerate(parts):
                flat(pts, c, e, (dx, -0.0012 * i, dz))
            m[name] = e
        rect = lambda w, h: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        block = lambda w, h, r: [(sx * (w / 2 - r) + r * math.cos(math.radians(q)), sz * (h / 2 - r) + r * math.sin(math.radians(q)))
                                 for sx, sz, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in range(q0, q0 + 91, 18)]
        # the lines
        smile = lambda w, h: stroke(lambda u: h * (abs(u) ** 2.4 - 0.5), w, 0.02)
        mouth('smile', (smile(0.21, 0.088), ink, 0, 0.012))
        mouth('small', (arc(0.09, 0.034, 0.018), ink, 0, 0))
        mouth('smirk', (stroke(lambda u: 0.02 * u + 0.024 * u * u + 0.014 * max(0, u) ** 3, 0.17, 0.02), ink, 0.012, -0.01))
        mouth('frown', (arc(0.16, -0.06, 0.02), ink, 0, -0.008))
        mouth('pout', (arc(0.08, -0.028, 0.019), ink, 0, 0))
        mouth('line', (stroke(lambda u: 0, 0.13, 0.019), ink, 0, 0))
        mouth('crooked', (stroke(lambda u: 0.016 * u + 0.013 * math.sin(u * 4.2), 0.16, 0.02), ink, 0, 0))
        mouth('wavy', (stroke(lambda u: 0.012 * math.cos(u * 3 * math.pi), 0.17, 0.018, n=48), ink, 0, 0))
        zig = [(-0.105 + 0.03 * i, 0.02 if i % 2 else -0.02) for i in range(8)]
        mouth('zigzag', ([(x, z - 0.013) for x, z in zig] + [(x, z + 0.013) for x, z in zig[::-1]], ink, 0, 0))
        mouth('whistle', (oval(0.056, 0.064), ink, 0.02, 0))
        # the open ones
        mouth('grin', (crescent(0.24, 0.004, 0.142), ink, 0, 0.066), (crescent(0.2, 0.0, 0.112), red, 0, 0.054), (oval(0.1, 0.05), tongue, 0, -0.028),
              ([(-0.092, 0), (0.092, 0), (0.078, -0.029), (-0.078, -0.029)], white, 0, 0.0535))
        mouth('toothy', (crescent(0.26, 0.032, 0.13), ink, 0, 0.066), (crescent(0.214, 0.036, 0.106), white, 0, 0.054),
              *[([(x - 0.0025, -0.106 * (1 - abs(x / 0.107) ** 2.6)), (x + 0.0025, -0.106 * (1 - abs(x / 0.107) ** 2.6)),
                  (x + 0.0025, -0.036 * (1 - (x / 0.107) ** 2)), (x - 0.0025, -0.036 * (1 - (x / 0.107) ** 2))], ink, 0, 0.054) for x in (-0.084, -0.056, -0.028, 0, 0.028, 0.056, 0.084)])
        mouth('o', (oval(0.074, 0.09), ink, 0, 0), (oval(0.044, 0.056), red, 0, -0.004))
        mouth('scream', (oval(0.15, 0.135), ink, 0, 0), (oval(0.12, 0.105), red, 0, 0), (oval(0.076, 0.038), tongue, 0, -0.03))
        mouth('wail', (oval(0.16, 0.17, a0=0, a1=180), ink, 0, -0.048), (oval(0.126, 0.13, a0=0, a1=180), red, 0, -0.036), (oval(0.086, 0.054, a0=0, a1=180), tongue, 0, -0.036))
        for name, w, h, n in (('teeth', 0.17, 0.066, 2), ('grimace', 0.22, 0.08, 3)):
            mouth(name, (block(w, h, 0.02), ink, 0, 0), (block(w - 0.026, h - 0.026, 0.01), white, 0, 0), (rect(w - 0.026, 0.005), ink, 0, 0),
                  *[(rect(0.005, h - 0.026), ink, i * (w - 0.026) / (2 * n), 0) for i in range(1 - n, n)])
        lick = lambda w, h: [(w / 2, 0)] + [(a, b - h + w / 2) for a, b in oval(w, w, a0=0, a1=-180)] + [(-w / 2, 0)]
        mouth('tongue', (lick(0.074, 0.084), ink, 0.03, -0.014), (lick(0.05, 0.07), tongue, 0.03, -0.014), (rect(0.005, 0.034), mat('#b8434e', 0.6), 0.03, -0.042), (smile(0.2, 0.066), ink, 0, 0.012))
        mouth('yuck', (lick(0.066, 0.074), ink, 0.024, 0.014), (lick(0.044, 0.061), tongue, 0.024, 0.014), (arc(0.16, -0.036, 0.02), ink, 0, 0.004))
        mouth('talk', (oval(0.13, 0.108), ink, 0, 0), (oval(0.1, 0.08), red, 0, 0), (oval(0.064, 0.03), tongue, 0, -0.02))

    def solid_eye(self, e, w, h, lid=None, glossy=None):
        """A black oval eye, w wide and h high. lid: (height, slope) of the eyelid that cuts it. glossy: with a shine (by default, what the character says)."""
        flat(lidded(w, h, *lid) if lid else oval(w, h), mat('#15110f', 0.6), e)
        if self.spec.get('glossy') if glossy is None else glossy:
            white = mat('#ffffff', 0.5)
            flat(oval(w * 0.32, h * (0.12 if lid else 0.2)), white, e, (w * 0.1, -0.002, lid[0] - h * 0.13 if lid else h * 0.28), (0, 14, 0))
            rim = [(w * 0.4 * math.cos(math.radians(q)), h * 0.41 * math.sin(math.radians(q))) for q in range(190, 251, 6)]
            thin = [(x + w * 0.09 * math.sin(math.pi * i / 10), y + h * 0.03 * math.sin(math.pi * i / 10)) for i, (x, y) in enumerate(rim)]
            flat(rim + thin[-2:0:-1], white, e, (0, -0.002, 0))

    def face(self, eyes, mouth, pupil=1.0, brow=None, look=(0, 0), blink=False, open_=None, k=1.0):
        """Sets the face. k: the little pop when it changes. open_: how open the talking mouth is (None = not talking)."""
        if self.whites and eyes in ('mad', 'down'):
            eyes = 'half'
        kind = 'shut' if blink and eyes not in ('joy', 'wink', 'cry', 'shy') else eyes
        off = (1e-4,) * 3
        for name, pair in self.eyes.items():
            for e in pair:
                q = k * (0.4 + 0.7 * pupil) if name == 'round' and not self.whites else k
                e.scale = (q, 1, q) if name == kind else off
                if name not in ('shut', 'joy') and not (self.whites and name in ('round', 'half')):   # solid eyes look by moving
                    e.delta_location.x, e.delta_location.z = look[0] * 0.016, look[1] * (0.004 if name in ('half', 'mad', 'down', 'cry') else 0.012)
        for p, z, _ in self.pupils:
            p.location.x, p.location.z = look[0] * 0.036, z + look[1] * (0.034 if z == 0 else 0.008)
            p.scale = (pupil, 1, pupil)
        for b, side in self.brows:
            b.scale = off if brow is None else (1, 1, 1)
            if brow:
                high, tilt = brow[2:] if len(brow) > 2 and side < 0 else brow[:2]
                b.location.z = 0.374 + high - (0.044 if eyes in ('half', 'mad', 'down', 'cry') else 0)
                b.rotation_euler.y = math.radians(-tilt * side)
        show = 'talk' if open_ is not None and open_ > 0.12 else mouth
        for name, o in self.mouths.items():
            o.scale = off if name != show else (k, 1, k) if show != 'talk' else (0.75 + 0.3 * open_, 1, 0.35 + 0.85 * open_)


# ---------------------------------------------------------------------- extras: anything worn. Add yours with @extra('name')
# head: z goes from 0 (chin) to 0.48 (crown) and the face is at y = -0.24.   torso: z from 0 to 0.76, its front at y = -0.19
EXTRAS = {}


def extra(name):
    def add(fn):
        EXTRAS[name] = fn
        return fn
    return add


def tuft(parent, points, width, color, name='tuft'):
    """One loose lock of hair along some points: wide in the middle and pointed at the end."""
    v, f, n = [], [], len(points)
    for i, (x, y, z) in enumerate(points):
        u = i / (n - 1)
        a = width / 2 * min(1, 0.55 + 1.6 * u) * (1 - u ** 3) + 0.002
        v += [(x - a, y, z), (x, y - a * 0.6, z), (x + a, y, z), (x, y + a * 0.6, z)]
    for i in range(n - 1):
        for j in range(4):
            p, q = i * 4 + j, i * 4 + (j + 1) % 4
            f.append((p, q, q + 4, p + 4))
    f += [(3, 2, 1, 0), tuple(range(4 * n - 4, 4 * n))]
    return obj(_mesh(name, v, f, False), mat(color, 0.6), parent)


@extra('sirius')
def _sirius(b, head, torso):
    """Sirius: a yellow streak and two tufts on top. His face is the same as everybody's."""
    c = b.spec['hair'][1]
    for side, high, lean in ((-1, 0.2, 0.17), (1, 0.23, 0.1)):       # the tufts
        tuft(head, [(side * (0.015 + lean * (k / 7) ** 1.6), 0.02, HEAD_H + 0.04 + high * math.sin(k / 7 * 1.9)) for k in range(8)], 0.075, shade(c, 1.05))
    for az0, az1, q0, q1, wide in ((14, 34, 38, 64, 0.085), (3, 5, 42, 60, 0.04)):   # the yellow streak
        tuft(head, [on_head(az0 + (az1 - az0) * k / 7, q0 + (q1 - q0) * k / 7, 0.125) for k in range(8)], wide, '#f4dc16', 'streak')


@extra('glasses')
def _glasses(b, head, torso):
    m = mat('#20242e', 0.4)
    for x in (-1, 1):
        ring = empty('lens', head, (x * 0.092, -B - 0.022, 0.268))
        for i in range(20):
            a = i * 18
            box((0.034, 0.016, 0.016), m, ring, (0.092 * math.cos(math.radians(a)), 0, 0.092 * math.sin(math.radians(a))), (0, 90 - a, 0), r=0.004)
        box((0.016, 0.26, 0.016), m, head, (x * (A + 0.012), -0.12, 0.28), r=0.004)
        box((0.08, 0.016, 0.016), m, head, (x * 0.222, -B - 0.012, 0.28), (0, 0, x * 18), r=0.004)


@extra('mustache')
def _mustache(b, head, torso):
    c = b.spec['hair'][1]
    for x in (-1, 1):
        box((0.12, 0.035, 0.045), c, head, (x * 0.055, -B - 0.012, 0.178), (0, x * 15, 0), r=0.014)


@extra('beard')
def _beard(b, head, torso):
    c = b.spec['hair'][1]
    r = rng('beard', b.name)
    for i in range(30):
        az = -104 + 208 * i / 29
        for z in (0.0, 0.06, 0.12, 0.18):
            if z > 0.06 and abs(az) < 38:
                continue
            p = on_head(az, 90, 0.012)
            box((0.075, 0.05, 0.09), shade(c, r.uniform(0.82, 1.12)), head, (p[0], p[1], z), (r.uniform(-12, 12), r.uniform(-12, 12), az), r=0.015)
    for x in (-1, 1):
        box((0.1, 0.03, 0.035), c, head, (x * 0.05, -B - 0.01, 0.185), (0, x * 12, 0), r=0.01)


@extra('tophat')
def _tophat(b, head, torso):
    m = mat('#1d2624', 0.7)
    tube(0.4, 0.035, m, head, (0, 0, 0.45), sides=32)
    tube(0.265, 0.4, m, head, (0, 0, 0.65), top=0.275, sides=32)
    tube(0.272, 0.07, '#d9a521', head, (0, 0, 0.505), sides=32)


@extra('beanie')
def _beanie(b, head, torso):
    c = b.spec.get('cap', '#2f7d8c')
    shell(mat(c, 0.95), head, lambda az: 0.36, 0.06)
    for i in range(44):                                             # the ribbed edge
        az = i * 360 / 44
        box((0.042, 0.04, 0.11), shade(c, 0.8), head, on_head(az, 62, 0.066)[:2] + (0.39,), (0, 0, az), r=0.015)
    ball(0.14, shade(c, 1.35), head, (0, 0, HEAD_H + 0.09))


@extra('cap')
def _cap(b, head, torso):
    c = b.spec.get('cap', '#e0443e')
    shell(mat(c, 0.85), head, lambda az: 0.36, 0.045)
    n = 18
    edge = [(0.25 * math.cos(math.pi * i / n), -0.17 - 0.3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    v = [(x, y, 0.385 - 0.25 * (abs(y) - 0.17) * 0.5) for x, y in edge] + [(x, y, 0.36 - 0.25 * (abs(y) - 0.17) * 0.5) for x, y in edge]
    f = [tuple(range(n, -1, -1)), tuple(range(n + 1, 2 * n + 2))] + [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]
    obj(_mesh('visor', v, f, False), mat(shade(c, 0.85), 0.85), head)


@extra('sash')
def _sash(b, head, torso):
    box((0.11, 0.012, 0.98), '#e8b12c', torso, (0, -U / 2 - 0.016, U), (0, 44, 0), r=0.004)
    tube(0.06, 0.02, '#d8453c', torso, (0.2, -U / 2 - 0.03, 0.18), (90, 0, 0), sides=16)


@extra('backpack')
def _backpack(b, head, torso):
    c = b.spec.get('backpack', '#d9483b')
    box((0.54, 0.22, 0.56), mat(c, 0.9), torso, (0, U / 2 + 0.11, 0.4), r=0.05)
    box((0.4, 0.07, 0.24), shade(c, 0.8), torso, (0, U / 2 + 0.24, 0.28), r=0.025)
    for x in (-0.26, 0.26):
        box((0.07, 0.014, 0.6), shade(c, 0.8), torso, (x, -U / 2 - 0.012, 0.46), r=0.004)
        box((0.07, U + 0.03, 0.014), shade(c, 0.8), torso, (x, 0, 2 * U + 0.004), r=0.004)
