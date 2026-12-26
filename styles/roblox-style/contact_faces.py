"""A quick look at the faces: Sirius, Teo and Maya side by side with every face of FACES, in one image (it doesn't touch any video).

    blender -b --factory-startup --python-exit-code 1 --python styles/roblox-style/contact_faces.py -- [contact_faces.png]

Sirius has the plain eyes, Teo has freckles and Maya freckles and the shine (glossy=True)."""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, 'engine'))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import kit  # noqa: E402
from cast import CAST, FACES, HIP, U, Body  # noqa: E402

WHO = ('sirius', 'teo', 'maya')
TILE_W, TILE_H, COLS, GAP = 768, 400, 6, 8
VIEW = 2.7                                           # how wide a tile is, in units
STEP = 0.88                                          # between one character and the next
NECK = HIP + 2 * U                                   # every head goes at this height, also the children's


def setup():
    kit.reset()
    kit.use_font(os.path.join(HERE, 'fonts', 'LilitaOne-Regular.ttf'))
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'BLENDER_EEVEE' if bpy.app.version >= (5, 0) else 'BLENDER_EEVEE_NEXT'
    r.resolution_x, r.resolution_y, r.resolution_percentage = TILE_W, TILE_H, 100
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('world')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value, bg.inputs[1].default_value = kit.rgb('#dfe8f5'), 0.75
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle = 2.2, 0.1
    sun.rotation_euler = (math.radians(48), 0, math.radians(-24))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', VIEW
    cam.location, cam.rotation_euler = (0, -8, NECK + 0.24), (math.radians(90), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    kit.box((8, 0.1, 8), kit.mat('#8fb7d9', 0.9), None, (0, 1.2, NECK), r=0)


def cast_():
    """The characters, once: between one tile and the next only their faces change."""
    setup()
    people = []
    for i, who in enumerate(WHO):
        b = Body(who, CAST[who], who)
        b.root.scale = (b.size,) * 3
        b.root.location = ((i - 1) * STEP, 0, NECK * (1 - b.size))
        for k in 'lr':                                 # without arms, so they don't cover the one beside
            b.J['sh_' + k].scale = (1e-4,) * 3
        people.append(b)
    kit.box((VIEW, 0.02, 0.2), kit.mat('#1b2230', glow=1.0), None, (0, -1.9, NECK - 0.37), r=0)
    return people, kit.text(' ', kit.mat('#ffffff', glow=1.0), None, (0, -2, NECK - 0.37), size=0.16)


def tile(people, sign, label, face, out, **more):
    for b in people:
        b.face(**{**FACES[face], **more})
    sign.data.body = label
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(out)
    im.colorspace_settings.name = 'Non-Color'
    px = np.empty(TILE_W * TILE_H * 4, np.float32)
    im.pixels.foreach_get(px)
    return px.reshape(TILE_H, TILE_W, 4)


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out = os.path.abspath(args[0] if args else os.path.join(HERE, 'contact_faces.png'))
    rows = math.ceil(len(FACES) / COLS)
    people, sign = cast_()
    sheet = np.ones((rows * (TILE_H + GAP) - GAP, COLS * (TILE_W + GAP) - GAP, 4), np.float32)
    with tempfile.TemporaryDirectory() as tmp:
        for i, name in enumerate(FACES):
            x, y = i % COLS * (TILE_W + GAP), (rows - 1 - i // COLS) * (TILE_H + GAP)      # Blender's rows go from the bottom up
            sheet[y:y + TILE_H, x:x + TILE_W] = tile(people, sign, name, name, os.path.join(tmp, '%d.png' % i))
    im = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0])
    im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(sheet.ravel())
    im.filepath_raw, im.file_format = out, 'PNG'
    im.save()
    print('SAVED', out, flush=True)


main()
