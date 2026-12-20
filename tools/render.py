# Marea (fictional skincare): bottles, jar, hero scenes and textures.  blender -b -P render.py -- <mode> <outdir>
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from studio import *
from mathutils import Vector, noise
MODE, OUT = args()[:2]
random.seed(7)

ink = mat('ink', '#14233f', 0, .28, coat=.4)
gold = mat('gold', '#c9a56a', 1, .24)
rubber = mat('rubber', '#f1e9dc', 0, .5)

def label(name, r, z0, z1, arc, parent):
    """Curved label facing -Y."""
    mt = mat('label-' + name, '#ffffff', 0, .55, image=os.path.join(HERE, f'label-{name}.png'))
    n, verts, uvs, faces = 120, [], [], []
    for i in range(n + 1):
        u = i / n; a = -arc / 2 + arc * u
        for v, z in ((0, z0), (1, z1)):
            verts.append((r * math.sin(a), -r * math.cos(a), z)); uvs.append((u, v))
    for i in range(n):
        a = i * 2
        faces.append((a, a + 2, a + 3, a + 1))
    mesh('label', verts, faces, mt, parent, uvs=uvs)

def arc_profile(cx, cz, r, a0, a1, n=8):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]

def serum(name='serum'):
    g = empty(name)
    glass = mat(name + '-glass', '#f2906c', 0, .26, trans=.5, ior=1.45, coat=.5)
    body = [(.001, 0)] + arc_profile(.62, .18, .18, -math.pi / 2, 0) + arc_profile(.45, 1.95, .35, 0, math.pi / 2) + [(.34, 2.36), (.34, 2.55), (.001, 2.55)]
    lathe('body', body, glass, g)
    label('serum', .806, .42, 1.82, 4.2, g)
    lathe('collar', [(.001, 2.5), (.43, 2.5), (.45, 2.53), (.45, 2.95), (.42, 2.98), (.001, 2.98)], gold, g)
    for k in range(48):
        a = 2 * math.pi * k / 48
        cyl('rib', .012, .36, (.45 * math.cos(a), .45 * math.sin(a), 2.74), gold, g, bevel=0, seg=8)
    bulb = [(.001, 2.98), (.27, 2.98), (.27, 3.08), (.2, 3.14)] + arc_profile(0, 3.55, .24, -.7, math.pi / 2, 12)
    lathe('bulb', bulb[:-1] + [(.001, 3.79)], rubber, g)
    return g

def mist(name='mist'):
    g = empty(name)
    glass = mat(name + '-glass', '#96d6cc', 0, .24, trans=.55, coat=.5)
    body = [(.001, 0)] + arc_profile(.4, .2, .2, -math.pi / 2, 0) + arc_profile(.2, 2.75, .4, 0, math.pi / 2) + [(.2, 3.16), (.2, 3.3), (.001, 3.3)]
    lathe('body', body, glass, g)
    label('mist', .606, .5, 2.4, 3.9, g)
    lathe('collar', [(.001, 3.22), (.27, 3.22), (.29, 3.25), (.29, 3.55), (.27, 3.58), (.001, 3.58)], ink, g)
    cyl('stem', .1, .2, (0, 0, 3.66), rubber, g)
    lathe('head', [(.001, 3.74), (.23, 3.74), (.25, 3.77), (.25, 4.06), (.2, 4.11), (.001, 4.11)], ink, g)
    cyl('nozzle', .055, .06, (0, -.27, 3.96), gold, g, 'y', .008)
    lathe('cap-ring', [(.235, 3.75), (.262, 3.76), (.262, 3.8), (.235, 3.81)], gold, g)
    return g

def cream(name='cream', lid=True):
    g = empty(name)
    glass = mat(name + '-glass', '#f4ede3', 0, .2, sss=.5, coat=.6)
    body = [(.001, 0)] + arc_profile(.93, .22, .22, -math.pi / 2, 0) + arc_profile(1.03, 1.0, .12, 0, math.pi / 2) + [(.98, 1.12), (.98, 1.2), (.001, 1.2)]
    lathe('body', body, glass, g)
    label('cream', 1.157, .3, .93, 4.4, g)
    if lid:
        lathe('lid', [(.001, 1.19), (1.17, 1.19), (1.2, 1.22), (1.2, 1.62), (1.17, 1.67), (1.1, 1.69), (.001, 1.69)], ink, g)
        lathe('lid-ring', [(1.195, 1.27), (1.212, 1.28), (1.212, 1.31), (1.195, 1.32)], gold, g)
    return g

MAKE = {'serum': serum, 'mist': mist, 'cream': cream}

floor = mesh('floor', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], mat('floor', '#ffffff', 0, 1), smooth=False)
floor.is_shadow_catcher = True

def lights(mood):
    for o in [o for o in scene.collection.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    if mood == 'day':
        world(.6)
        area((-6, -5, 9), 1500, 2.2, color=(1, .95, .88))
        area((7, -3, 4), 260, 6, color=(1, .86, .8)); area((3, 5, 5), 350, 2, 7, (.8, .92, 1))
    else:
        world(.12, color='#6f74c8')
        area((-6, -3, 6), 420, 1.6, color=(.5, .6, 1))
        area((5, 3, 3), 620, 1.2, 6, (1, .45, .7)); area((-3, 6, 7), 380, 3, color=(.55, .45, 1)); area((2, -8, 3), 120, 8, color=(.75, .8, 1))

def show(*objs):
    keep = {floor}
    for o in objs:
        keep.add(o); keep.update(o.children_recursive)
    for o in scene.collection.objects:
        if o.type != 'LIGHT': o.hide_render = o not in keep

def podium(name, r, h, loc, material):
    g = empty(name); g.location = loc
    lathe('p', [(.001, 0), (r - .06, 0), (r, .06), (r, h - .06), (r - .06, h), (.001, h)], material, g)
    return g

def pebble(loc, size, material):
    n, m, verts, faces = 48, 24, [], []
    for j in range(m + 1):
        t = math.pi * j / m
        for i in range(n):
            p = 2 * math.pi * i / n
            v = Vector((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t) * .55))
            v *= size * (1 + noise.noise(v * 1.4 + Vector(loc)) * .22)
            verts.append(v)
    for j in range(m):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    o = mesh('pebble', verts, faces, material)
    o.location = (loc[0], loc[1], size * .5); return o

stone = mat('stone', '#e9d9c6', 0, .85, bump=('noise', 9, .5, .03))
wet = mat('wet', '#4a5168', 0, .2, coat=.8, bump=('noise', 3, .3, .02))

def hero_scene():
    a, b, c = mist('h-mist'), serum('h-serum'), cream('h-cream')
    p1 = podium('p1', 1.05, 1.25, (-1.55, .9, 0), stone)
    p2 = podium('p2', 1.25, .55, (.35, .1, 0), stone)
    p3 = podium('p3', 1.6, .28, (2.1, -1.35, 0), stone)
    a.location = (-1.55, .9, 1.25); b.location = (.35, .1, .55); c.location = (2.1, -1.35, .28)
    a.rotation_euler.z = math.radians(8); c.rotation_euler.z = math.radians(-14); b.rotation_euler.z = math.radians(-4)
    pebbles = [pebble((-2.2, -1.6, 0), .55, wet), pebble((-1.35, -2.1, 0), .27, wet), pebble((3.9, .2, 0), .42, wet)]
    return [a, b, c, p1, p2, p3] + pebbles

setup()
HERO = hero_scene()

def hero(mood, samples, size):
    lights(mood); show(*HERO); view(0, 13, 25, (.3, -.1, 2.05), 90)
    scene.view_settings.exposure = 0 if mood == 'day' else .25
    render(OUT, 'hero-' + mood, *size, samples)

PRODUCTS = {}
def product(kind, samples, size, name=None):
    if kind not in PRODUCTS: PRODUCTS[kind] = MAKE[kind]()
    lights('day'); show(PRODUCTS[kind]); scene.view_settings.exposure = 0
    top = {'serum': 3.79, 'mist': 4.11, 'cream': 1.69}[kind]
    view(0, 11 if kind != 'cream' else 20, {'serum': 15.5, 'mist': 16.5, 'cream': 12.5}[kind], (0, 0, top / 2 - .05), 90)
    render(OUT, name or kind, *size, samples)

# ---- ingredient textures, seen from above ----
def sheet(name, material, height, n=300, size=4.0):
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - .5) * size, (j / n - .5) * size
            verts.append((x, y, height(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    return mesh(name, verts, faces, material)

def droplet(x, y, r, material):
    prof = [(.001, 0)] + [(r * math.cos(t), r * .42 * math.sin(t)) for t in [math.pi / 2 * i / 14 for i in range(15)]]
    o = lathe('drop', prof[:-1] + [(.001, r * .42)], material, seg=72); o.location = (x, y, .0); return o

def textures(samples, size):
    def swirl(x, y):
        r, a = math.hypot(x, y), math.atan2(y, x)
        wave = math.sin(r * 7.5 - a * 2 + noise.noise(Vector((x, y, 0))) * 1.6)
        return .17 * math.copysign(abs(wave) ** .7, wave) * math.exp(-r * .16) + .03 * noise.noise(Vector((x * 2.4, y * 2.4, 1)))
    cream_top = sheet('swirl', mat('whip', '#f3e7da', 0, .34, sss=.4, coat=.3), swirl)

    oil_bg = sheet('oil-bg', mat('oil-bg', '#f0a284', 0, .6), lambda x, y: -.001, 2)
    oil = mat('oil', '#ffe0bd', 0, .02, trans=1, ior=1.18)
    drops = [droplet(x, y, r, oil) for x, y, r in ((-.35, .25, .72), (.8, -.55, .42), (.7, .75, .22), (-.9, -.85, .3), (.05, -.95, .13), (1.3, .2, .1), (-1.25, .9, .16))]

    kelp_bg = sheet('kelp-bg', mat('kelp-bg', '#cfe6df', 0, .7), lambda x, y: -.3, 2)
    leaf = mat('kelp', '#3f7d55', 0, .22, sss=.3, coat=.7, bump=('noise', 7, .5, .05))
    ribbons = []
    for k, (x0, phase, width) in enumerate(((-1.1, .3, .34), (-.2, 2.1, .46), (.75, 4.0, .3), (1.35, 1.2, .24))):
        path = [Vector((x0 + .28 * math.sin(t * 2.3 + phase) + t * .12, t, .05 * k + .12 * math.sin(t * 3.1 + phase))) for t in [-2.3 + 4.6 * i / 80 for i in range(81)]]
        ribbons.append(sweep('ribbon', path, lambda t, w=width: (w * (.35 + .65 * math.sin(math.pi * t) ** .5) * (1 + .12 * math.sin(t * 46)), .045, 2), leaf, up=(1, 0, 0)))

    lights('day'); scene.view_settings.exposure = -.1
    view(0, 90, 10, (0, 0, 0), ortho=3.0)
    for name, objs in (('tex-cream', [cream_top]), ('tex-oil', [oil_bg] + drops), ('tex-kelp', [kelp_bg] + ribbons)):
        show(*objs); floor.hide_render = True
        render(OUT, name, size, size, samples)

if MODE == 'test':
    hero('day', 40, (900, 850)); hero('night', 40, (900, 850))
    for k in MAKE: product(k, 32, (450, 600), 'test-' + k)
    textures(32, 450)
else:
    hero('day', 180, (1800, 1700)); hero('night', 180, (1800, 1700))
    for k in MAKE: product(k, 150, (900, 1200))
    textures(96, 900)
