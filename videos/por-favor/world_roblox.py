"""The world of "por favor": the narrator, the deaf genie on his cloud, the restaurant, the school and the magic."""
import math

import bpy

from roblox_style import *
from kit import *
from cast import U, EXTRAS, extra, shade, shell, oval
from places import *

character('mesero', skin='#f0c096', hair=('flat', '#231a18'), top=('suit', '#2a2a38', '#f6efe0'), legs='#2a2a38', shoes='#17120f', extra=['mustache'])
character('chef', skin='#c98a5c', hair=('sides', '#3a2a22'), top=('apron', '#d9d4ca', '#ffffff'), legs='#54606e', shoes='#2a211d', extra=['gorro_chef', 'mustache'])
character('nina1', skin='#f6cda8', hair=('puffs', '#a5522a'), top=('stripes', '#f27aa0', '#fff1f5'), legs='#6a5a9c', shoes='#ffffff', height=0.74, lashes=True)
character('nino2', skin='#a9683f', hair=('curls', '#22170f'), top=('tee', '#f2b632', '#d9483b'), legs='#2f5288', shoes='#e2453c', height=0.74)
character('nino3', skin='#eab98e', hair=('spikes', '#d98f3e'), top=('tee', '#58a85a', '#ffffff'), legs='#4a4a5c', shoes='#2a211d', height=0.74)
character('piedra', skin='#8fa3bd', hair=('messy', '#75879f'), top=('tee', '#8497b0', '#9aaec8'), legs='#7a8da6', shoes='#6c7d95')
character('vecino', skin='#eab98e', hair=('messy', '#6e4526'), top=('tee', '#d9674f', '#fff1cf'), legs='#4a5a3c', shoes='#4a3328')
GENIO = dict(skin='#b993dd', hair=('sides', '#f7f4ee'), top=('vest', '#f3e3c2', '#8a3f78'), legs='#b993dd', shoes='#b993dd', height=0.95, brows='#f7f4ee')
character('genio', **GENIO, extra=['beard', 'genio'])
character('genio_tonto', **GENIO, extra=['beard', 'genio', 'tonto'])


@extra('gorro_chef')
def gorro_chef(b, head, torso):
    m = mat('#ffffff', 0.9)
    tube(0.27, 0.2, m, head, (0, 0, 0.5))
    for i in range(6):
        a = i * math.pi / 3
        ball((0.3, 0.3, 0.26), m, head, (0.17 * math.cos(a), 0.17 * math.sin(a), 0.68))


@extra('genio')
def genio(b, head, torso):
    """No legs: a tail of smoke. A long beard, a sleeping cap and a brass ear trumpet."""
    for k in 'lr':
        for o in list(b.J['hip_' + k].children_recursive):
            bpy.data.objects.remove(o)
    skin = mat('#b993dd', 0.6)
    for x, z, s in ((0, -0.05, 0.66), (0.05, -0.27, 0.5), (0.14, -0.46, 0.34), (0.26, -0.6, 0.2)):
        ball((s, s * 0.75, 0.42), skin, b.J['hips'], (x, 0, z))
    box((0.4, 0.09, 0.46), mat('#f7f4ee', 0.9), head, (0, -0.27, -0.19), r=0.04, taper=0.35)
    cap = mat('#f2b632', 0.9)
    shell(cap, head, lambda az: 0.36, 0.05)
    tube(0.22, 0.3, cap, head, (-0.08, 0, 0.62), (0, -28, 0), top=0.13)
    tube(0.13, 0.32, cap, head, (-0.27, 0, 0.71), (0, -88, 0), top=0.05)
    ball(0.15, '#ffffff', head, (-0.44, 0, 0.68))
    brass = mat('#e0a92e', 0.3, metal=0.6)
    tube(0.035, 0.34, brass, head, (0.38, -0.05, 0.36), (0, 58, 0), top=0.07)
    tube(0.07, 0.14, brass, head, (0.58, -0.05, 0.485), (0, 58, 0), top=0.19)


@extra('tonto')
def tonto(b, head, torso):
    for i, (p, z, kind) in enumerate(b.pupils):                     # cross-eyed
        p.delta_location.x = -0.04 if i < 2 else 0.04
    flat(oval(0.1, 0.15, a0=180, a1=360), mat('#e8626c', 0.6), head, (0.03, -0.262, 0.11))
    d = make('pato', scale=0.42)
    d.parent, d.location = head, (0.02, 0, 0.62)


# ---------------------------------------------------------------- things
@prop('aviso')
def aviso(g, **o):
    for x in (-0.8, 0.8):
        box((0.12, 0.12, 2.2), mat('#8a5a38', 0.9), g, (x, 0.06, 1.1), r=0.02)
    box((2.3, 0.12, 1.36), '#d9382f', g, (0, 0, 1.95), r=0.05)
    box((2.12, 0.06, 1.18), '#fffaf0', g, (0, -0.05, 1.95), r=0.03)
    text('PROHIBIDO', mat('#d9382f', 0.7), g, (0, -0.1, 2.3), size=0.4, depth=0.005)
    text('DECIR', mat('#231a18', 0.7), g, (0, -0.1, 1.98), size=0.26, depth=0.005)
    text('POR FAVOR', mat('#231a18', 0.7), g, (0, -0.1, 1.64), size=0.38, depth=0.005)


@prop('nube')
def nube(g, trompeta=False, **o):
    m = mat('#f6f8ff', 0.95)
    for x, y, z, s in ((0, 0, 0, 0.95), (0.55, 0.05, -0.04, 0.72), (-0.55, 0.05, -0.02, 0.76), (0.26, -0.25, -0.1, 0.62), (-0.28, -0.25, -0.1, 0.62), (0.92, 0, -0.1, 0.44), (-0.92, 0, -0.1, 0.44)):
        ball((s, s * 0.85, s * 0.72), m, g, (x, y, z))
    if trompeta:                                                     # the clue: his ear trumpet peeks out
        brass = mat('#e0a92e', 0.3, metal=0.6)
        tube(0.04, 0.4, brass, g, (0.3, -0.1, 0.42), (0, 25, 0), top=0.07)
        tube(0.07, 0.16, brass, g, (0.42, -0.1, 0.67), (0, 25, 0), top=0.2)


@prop('globo')
def globo(g, texto='POR FAVOR', w=1.7, color='#231a18', **o):
    dark = mat('#231a18', 0.8)
    box((w + 0.09, 0.03, 0.59), dark, g, (0, 0.03, 0.5), r=0.014)
    box((w, 0.05, 0.5), mat('#ffffff', glow=0.95), g, (0, 0, 0.5), r=0.02)
    flat([(-0.15, 0.27), (0.13, 0.27), (-0.08, 0)], mat('#ffffff', glow=0.95), g, (0, -0.027, 0))
    text(texto, mat(color, glow=1.0), g, (0, -0.04, 0.5), size=0.34)


@prop('pato')
def pato(g, **o):
    y, k = mat('#ffd21f', 0.35), mat('#17120f', 0.4)
    ball((0.62, 0.86, 0.5), y, g, (0, 0.05, 0.25))
    ball((0.3, 0.3, 0.3), y, g, (0, 0.42, 0.42))
    ball((0.46, 0.46, 0.44), y, g, (0, -0.2, 0.66))
    box((0.24, 0.2, 0.08), '#f2801c', g, (0, -0.46, 0.62), r=0.035)
    for x in (-1, 1):
        ball(0.075, k, g, (x * 0.13, -0.39, 0.74))
        ball((0.12, 0.42, 0.28), y, g, (x * 0.31, 0.08, 0.3))


@prop('corona')
def corona(g, **o):
    m = mat('#ffc928', 0.3, metal=0.5)
    tube(0.29, 0.13, m, g, (0, 0, 0.06), sides=24)
    for i in range(7):
        a = i * 2 * math.pi / 7
        tube(0.075, 0.2, m, g, (0.25 * math.cos(a), 0.25 * math.sin(a), 0.2), top=0.0, sides=8)
        ball(0.06, '#e2453c', g, (0.25 * math.cos(a), 0.25 * math.sin(a), 0.31))


@prop('hielo')
def hielo(g, **o):
    m = mat('#8fd8fe', 0.08)
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.8
    m.surface_render_method = 'BLENDED'
    box((1.05, 0.9, 0.85), m, g, (0, 0, 0.42), r=0.07)
    w = mat('#ffffff', glow=0.9)
    for x, z, s in ((-0.3, 0.6, 0.3), (-0.2, 0.5, 0.2), (0.28, 0.25, 0.22)):
        box((0.05, 0.02, s), w, g, (x, -0.455, z), (0, 35, 0), r=0.008)


@prop('plato')
def plato(g, **o):
    tube(0.2, 0.035, mat('#ffffff', 0.3), g, (0, 0, 0), top=0.29)


@prop('bandeja')
def bandeja(g, **o):
    tube(0.4, 0.035, mat('#c9ced6', 0.25, metal=0.6), g)


@prop('olla')
def olla(g, **o):
    tube(0.36, 0.4, mat('#5a6270', 0.35, metal=0.5), g, (0, 0, 0.2))
    for i in range(16):
        a = i * 2.4
        ball((0.16, 0.16, 0.12), '#fffaf0' if i % 3 else '#6b4a2c', g, (0.021 * i * math.cos(a), 0.021 * i * math.sin(a), 0.42))


@prop('silla')
def silla(g, **o):
    c = mat('#a5522a', 0.7)
    box((0.7, 0.55, 0.08), c, g, (0, 0, 0.44), r=0.02)
    box((0.7, 0.08, 0.8), c, g, (0, 0.3, 0.86), r=0.03)
    for x in (-0.28, 0.28):
        for y in (-0.2, 0.26):
            box((0.08, 0.08, 0.44), c, g, (x, y, 0.22), r=0.01)


@prop('escoba')
def escoba(g, **o):
    tube(0.03, 1.5, '#b9773f', g, (0, 0, 0))
    box((0.4, 0.14, 0.34), '#e8b85a', g, (0, 0, -0.85), r=0.03, taper=1.3)


# ---------------------------------------------------------------- effects
def chispas(w, at, t, n=16, size=1.0):
    """The genie's magic: golden sparks that burst out (0.7 s). Always the same."""
    r = rng('chispas', t, n)
    for i in range(n):
        a, e, v, s = r.uniform(0, 6.28), r.uniform(-0.6, 1.2), r.uniform(0.7, 1.5) * size, r.uniform(0.07, 0.15)
        o = box((1, 1, 1), mat('#ffe04a' if i % 3 else '#ffffff', glow=2.5), None, at, (45, 45, 0), r=0.1)

        def fn(x, o=o, a=a, e=e, v=v, s=s):
            u = (x - t) / 0.7
            d = v * (1 - (1 - clamp(u)) ** 3)
            o.location = (at[0] + math.cos(a) * math.cos(e) * d, at[1] + math.sin(a) * math.cos(e) * d * 0.6, at[2] + math.sin(e) * d)
            o.scale = (max(1e-4, s * (1 - clamp(u)) if 0 <= u <= 1 else 0),) * 3
        w.animate(fn)


def solo(w, a, t0=-9.0, t1=99.0):
    """An actor that is only there from t0 to t1. Call it after everything else that moves it."""
    def fn(t):
        if not t0 <= t < t1:
            a.b.root.scale = (1e-4,) * 3
    w.animate(fn)


def congelar(w, a, t0):
    """Stone: from t0 on it doesn't even breathe."""
    a.stare()
    w.animate(lambda t: a.update(t0))


def en_nube(w, a, scale=1.0):
    """The genie's cloud: under him, wherever he floats. Both bob together."""
    n = w.prop('nube', scale=scale)

    def fn(t):
        x, y = a.pos(t)
        k = 0.05 * math.sin(t * 2.3)
        a.b.root.location.z += k
        n.location = (x, y - 0.05, a.floor + 0.3 + k)
        n.rotation_euler.z = math.radians(4 * math.sin(t * 1.3))
    w.animate(fn)
    return n


def sigue(w, a, high=2.75, scale=0.8, late=0.3, trompeta=True):
    """The little cloud that follows somebody, a bit late."""
    n = w.prop('nube', scale=scale, trompeta=trompeta)

    def fn(t):
        x, y = a.pos(max(0, t - late))
        n.location = (x, y + 0.1, high + 0.07 * math.sin(t * 2.6))
    w.animate(fn)
    return n


def cae(w, o, at, t, turn=0.0, bounce=0.25):
    """A thing falls from the sky, lands at t (at = where) and bounces once."""
    def fn(now):
        s = now - t
        z = 13 * s * s if s < 0 else max(0, bounce * math.sin(clamp(s / 0.35) * math.pi))
        o.location = (at[0], at[1], at[2] + min(z, 9))
        o.rotation_euler.y = math.radians(turn * min(0, s))
        for c in o.children_recursive:
            c.hide_render = s < -0.75
    w.animate(fn)
    return o


def patos(w, t0, spots, scale=0.5, step=0.12):
    r = rng('patos', t0)
    for i, (x, y) in enumerate(spots):
        cae(w, w.prop('pato', yaw=r.uniform(-60, 60), scale=scale), (x, y, 0), t0 + i * step, r.uniform(-300, 300))


def zetas(w, at, t0, t1):
    """Z z z: he's asleep."""
    for i in range(3):
        o = text('Z', mat('#ffffff', glow=1.0), None, at, size=0.34)

        def fn(t, o=o, i=i):
            u = ((t + i * 0.5) % 1.5) / 1.5
            o.location = (at[0] + 0.55 * u, at[1], at[2] + 0.9 * u)
            o.scale = (max(1e-4, (0.5 + 0.8 * u) * smooth((1 - u) * 5) if t0 <= t < t1 else 0),) * 3
        w.animate(fn)


def humo(w, at, t0, n=12):
    """The rice burns: flames and dark smoke that never stop."""
    r = rng('humo')
    for i in range(n):
        fire = i % 3 == 0
        m, q, dx = mat('#ff8a1f', glow=2.2) if fire else mat('#4a464c', 0.95), i / n, r.uniform(-0.2, 0.2)
        o = ball(1, m, None, at)

        def fn(t, o=o, q=q, dx=dx, fire=fire):
            u = (t * (1.8 if fire else 0.9) + q * 3) % 1
            o.location = (at[0] + dx * (1 + u), at[1], at[2] + (0.45 if fire else 1.5) * u)
            s = (0.3 * (1 - u) if fire else 0.12 + 0.24 * u) * smooth((t - t0) / 0.2) * smooth((1 - u) * 4)
            o.scale = (max(1e-4, s),) * 3
        w.animate(fn)


# ---------------------------------------------------------------- places
def cuarto(w, wall, floor1, floor2, half=5.0, back=3.2, time='day'):
    """A big room, open on the camera's side, with a checkered floor."""
    light(time, 0.85)
    ground('#6f5a48')
    for i in range(int(half)*2):
        for j in range(13):
            box((0.99, 0.99, 0.06), floor1 if (i + j) % 2 else floor2, at=(-half + 0.5 + i, back - 0.5 - j, -0.03), r=0.01)
    p = mat(wall, 0.9)
    box((2 * half, 0.15, 9), p, at=(0, back, 4.5), r=0)
    for s in (-1, 1):
        side = w.wall(box((0.15, 13, 9), p, at=(s * half, back - 6.5, 4.5), r=0), (-s, 0))
        side.visible_shadow = False                                  # the sun comes in: faces stay bright
    box((2 * half, 0.05, 0.9), shade(wall, 0.72), at=(0, back - 0.09, 0.45), r=0.01)


@place('restaurante')
def restaurante(w, **o):
    cuarto(w, '#f2c078', '#f7ead0', '#c9533c')
    for x in (-3.4, -0.3):
        box((1.7, 0.06, 1.3), '#fffaf0', at=(x, 3.1, 2.3), r=0.02)
        box((1.5, 0.05, 1.1), mat('#8fd0ea', glow=0.9), at=(x, 3.07, 2.3), r=0.01)
        box((0.07, 0.05, 1.1), '#fffaf0', at=(x, 3.04, 2.3), r=0.01)
    box((1.9, 0.08, 1.2), '#2c4a3c', at=(3.0, 3.08, 2.75), r=0.03)
    text('MENÚ', mat('#fffaf0', glow=0.9), None, (3.0, 3.02, 3.05), size=0.34)
    text('ARROZ', mat('#ffd23e', glow=0.9), None, (3.0, 3.02, 2.62), size=0.3)
    make('table', (-2.6, 1.0), w=3.0, d=0.8, h=0.78, color='#fffaf0')
    for x in (-3.4, -1.8):
        make('silla', (x, 1.85))
        make('plato', (x, 0.95, 0.85))
    box((2.6, 0.8, 0.95), mat('#7a4a34', 0.7, noise=0.1), at=(3.1, 1.2, 0.47), r=0.03)
    box((2.75, 0.95, 0.08), '#e9e3d6', at=(3.1, 1.2, 0.98), r=0.02)
    make('olla', (2.15, 1.15, 1.02))


@place('salon')
def salon(w, **o):
    cuarto(w, '#a9d8c4', '#d9a86a', '#c8945a')
    box((4.7, 0.1, 1.9), '#8a5a38', at=(0, 3.08, 2.35), r=0.03)
    box((4.5, 0.06, 1.7), '#24503f', at=(0, 3.02, 2.35), r=0.01)
    chalk = mat('#ffffff', glow=0.9)
    text('MALA EDUCACIÓN', mat('#ffd23e', glow=0.9), None, (0, 2.97, 2.9), size=0.44)
    text('1. GRITAR', chalk, None, (-0.9, 2.97, 2.35), size=0.36)
    text('2. EMPUJAR', chalk, None, (-0.78, 2.97, 1.9), size=0.36)
    for x in (-1.4, 0, 1.4):
        make('table', (x, -0.65), w=1.1, d=0.55, h=0.5)
        box((0.4, 0.28, 0.06), '#e2453c', at=(x, -0.65, 0.57), r=0.01)


# ---------------------------------------------------------------- test shots
@scene('test-genio')
def test_genio(w):
    w.place('street')
    g = w.actor('genio', (0, 0, 0.7), 15, 'sleepy')
    en_nube(w, g)
    zetas(w, (0.5, -0.3, 2.7), 0, 1)
    g.face('surprise', 1)
    g.point(2, 0.95, up=-20)
    g.face('happy', 2)
    g.think(3, 0.95)
    g.face('worried', 3)
    chispas(w, (0, -0.4, 1.9), 2.2)
    w.cam(0, g, 'full', room=0.3)


@scene('test-tonto')
def test_tonto(w):
    w.place('street', time='sunset')
    g = w.actor('genio_tonto', (0, 0, 0.7), 0, 'surprise')
    en_nube(w, g)
    w.cam(0, g, 'medium', room=0.2)


@scene('test-cosas')
def test_cosas(w):
    w.place('street')
    w.prop('aviso', (0, 1.2))
    a = w.actor('sirius', (-2.2, 0), 0, 'happy')
    s = w.actor('piedra', (2.2, 0), 0, 'worried')
    congelar(w, s, 0.1)
    c = w.prop('corona')
    c.parent, c.location = a.b.J['head'], (0, 0, 0.5)
    sigue(w, a)
    w.prop('pato', (-0.9, -0.4), yaw=30)
    w.prop('hielo', (0.6, -0.4))
    w.prop('globo', (1.9, 0, 2.1))
    w.cam(0, [a, s, (0, 0, 3.6)], 'full')


@scene('test-rest')
def test_rest(w):
    w.place('restaurante')
    c = w.actor('chef', (2.9, 2.1), 0, 'scared')
    m = w.actor('mesero', (1.2, 0), -20)
    for n, x in (('beto', -3.4), ('maya', -1.8)):
        w.actor(n, (x, 1.75), 0).sit()
    humo(w, (2.45, 1.1, 1.45), 0)
    w.cam(0, [(-4, 1, 2.4), (4, 1, 2.4)], 'wide')
    w.cam(1, c, 'full', az=-10)


@scene('test-salon')
def test_salon(w):
    w.place('salon')
    w.actor('ines', (2.3, 1.7), -20, 'angry')
    for n, x in (('nina1', -1.9), ('nino2', 0), ('nino3', 1.9)):
        w.actor(n, (x, 0), 0, 'angry')
    w.cam(0, list(w.actors), 'full')


@scene('test-sirius')
def test_sirius(w):
    """Sirius: the four sides and his faces."""
    w.place('street')
    a = w.actor('sirius', (0, 0), 0, 'calm')
    for i, y in enumerate((-90, 180, 90, 0)):
        a.turn(y, i + 0.9, 0.05)
    for i, f in enumerate(('happy', 'surprise', 'worried', 'scared', 'angry', 'laugh')):
        a.face(f, 4 + i * 0.5 + 0.05)
    w.cam(0, a, 'full', turn=0)
    w.cam(4, a, 'close', turn=0)
