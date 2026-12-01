import bpy
import math
import os
from mathutils import Vector

# ALEX VIDEO STUDIO V2
# 120 frames | 24 FPS | 720x1280 | Blender Workbench

START, END, FPS = 1, 120, 24
WIDTH, HEIGHT = 720, 1280
OUT = os.environ.get("ALEX_FRAMES_DIR", "/tmp/alex_frames")

# Reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# Materials
def material(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    return m

BLUE = material("Alex blue hoodie", (0.035, 0.12, 0.62))
BLUE_DARK = material("Hoodie cuffs", (0.018, 0.055, 0.28))
PANTS = material("Dark trousers", (0.025, 0.035, 0.075))
SKIN = material("Warm skin", (0.78, 0.50, 0.32))
HAIR = material("Dark brown hair", (0.075, 0.025, 0.009))
EYES = material("Eyes", (0.006, 0.008, 0.015))
MOUTH = material("Mouth", (0.16, 0.025, 0.025))
SHOES = material("Shoes", (0.008, 0.012, 0.025))
FLOOR = material("Academy floor", (0.20, 0.24, 0.31))
WALL = material("Academy wall", (0.12, 0.16, 0.23))
GOLD = material("Academy trim", (0.78, 0.43, 0.07))
PURPLE = material("Void purple", (0.48, 0.025, 0.90))
PURPLE_DARK = material("Void particles", (0.20, 0.008, 0.42))

# Helpers
def cube(name, loc, dims, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("Soft block edges", "BEVEL")
        b.width = bevel
        b.segments = 2
        o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def sphere(name, loc, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=12, radius=radius, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location = loc
    if parent:
        parent_keep_world(o, parent)
    return o

def parent_keep_world(obj, parent):
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world
    bpy.context.view_layer.update()

def key_rot(obj, frame, degrees):
    obj.rotation_euler.x = math.radians(degrees)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)

def visible_key(obj, visible, frame):
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render", frame=frame)

# Academy environment
cube("Floor", (0, 0, -0.20), (18, 30, 0.35), FLOOR, 0.04)
cube("Back wall", (0, 5, 3.4), (15, 0.35, 7), WALL, 0.04)
for x in (-5.2, -2.7, 2.7, 5.2):
    cube("Gold pillar", (x, 4.72, 2.75), (0.42, 0.45, 5.5), GOLD)
cube("Top trim", (0, 4.68, 5.55), (12, 0.48, 0.22), GOLD)

# Alex root
root = empty("ALEX_ROOT", (0, 0, 0))
torso = cube("Blue hoodie torso", (0, 0, 2.02), (1.02, 0.62, 1.12), BLUE)
parent_keep_world(torso, root)
neck = cube("Neck", (0, 0, 2.62), (0.30, 0.34, 0.25), SKIN)
parent_keep_world(neck, root)

# Head pivot and face
head_pivot = empty("Head pivot", (0, 0, 2.72), root)
for obj in (
    cube("Head", (0, -0.015, 3.08), (0.84, 0.72, 0.78), SKIN),
    cube("Hair cap", (0, -0.015, 3.49), (0.90, 0.77, 0.22), HAIR),
    cube("Front fringe", (0, -0.385, 3.39), (0.62, 0.08, 0.20), HAIR),
):
    parent_keep_world(obj, head_pivot)

eyes, brows = [], []
for side, label in ((-1, "left"), (1, "right")):
    eye = cube(label + " eye", (side*0.19, -0.382, 3.10),
               (0.095, 0.045, 0.115), EYES, 0.008)
    parent_keep_world(eye, head_pivot)
    eyes.append(eye)
    brow = cube(label + " eyebrow", (side*0.19, -0.405, 3.265),
                (0.16, 0.055, 0.045), HAIR, 0.008)
    parent_keep_world(brow, head_pivot)
    brows.append(brow)

mouths = {
    "neutral": cube("Mouth neutral", (0, -0.382, 2.91), (0.19, 0.045, 0.035), MOUTH, 0.006),
    "surprised": cube("Mouth surprised", (0, -0.385, 2.91), (0.105, 0.045, 0.15), MOUTH, 0.012),
    "smile": cube("Mouth smile", (0, -0.385, 2.895), (0.22, 0.045, 0.045), MOUTH, 0.012),
}
for o in mouths.values():
    parent_keep_world(o, head_pivot)
    visible_key(o, False, START)

# Arms: upper arm and forearm are children of shoulder/elbow pivots.
arms = []
for side, label in ((-1, "Left"), (1, "Right")):
    shoulder = empty(label + " shoulder", (side*0.53, 0, 2.42), root)
    upper = cube(label + " upper arm", (side*0.58, 0, 2.06),
                 (0.39, 0.48, 0.78), BLUE)
    parent_keep_world(upper, shoulder)
    elbow = empty(label + " elbow", (side*0.58, 0, 1.68), shoulder)
    forearm = cube(label + " forearm", (side*0.58, 0, 1.40),
                   (0.34, 0.43, 0.62), BLUE_DARK)
    hand = cube(label + " hand", (side*0.58, -0.01, 1.08),
                (0.29, 0.34, 0.27), SKIN)
    parent_keep_world(forearm, elbow)
    parent_keep_world(hand, elbow)
    arms.append((shoulder, elbow, side))

# Legs: thigh and shin are children of hip/knee pivots.
legs = []
for side, label in ((-1, "Left"), (1, "Right")):
    hip = empty(label + " hip", (side*0.255, 0, 1.52), root)
    thigh = cube(label + " thigh", (side*0.255, 0, 1.16),
                 (0.43, 0.50, 0.76), PANTS)
    parent_keep_world(thigh, hip)
    knee = empty(label + " knee", (side*0.255, 0, 0.78), hip)
    shin = cube(label + " shin", (side*0.255, 0, 0.43),
                (0.39, 0.46, 0.70), PANTS)
    shoe = cube(label + " shoe", (side*0.255, -0.15, 0.06),
                (0.44, 0.72, 0.25), SHOES)
    parent_keep_world(shin, knee)
    parent_keep_world(shoe, knee)
    legs.append((hip, knee, side))

# Purple orb and orbiting particles
orb = sphere("Purple void orb", (-1.55, -0.35, 2.65), 0.40, PURPLE)
for frame, factor in ((1, .85), (28, 1.05), (55, .90), (82, 1.18), (120, .95)):
    orb.scale = (factor,)*3
    orb.keyframe_insert(data_path="scale", frame=frame)

for i in range(8):
    angle0 = math.tau*i/8
    p = sphere("Void particle %02d" % i,
               (-1.55+math.cos(angle0)*.66, -.35, 2.65+math.sin(angle0)*.66),
               .065, PURPLE_DARK)
    for f in range(START, END+1):
        a = angle0 + (f-1)*.035
        p.location.x = -1.55 + math.cos(a)*.66
        p.location.z = 2.65 + math.sin(a)*.66
        p.keyframe_insert(data_path="location", frame=f)

# Camera
bpy.ops.object.camera_add(location=(4.3, -13.5, 5.1))
camera = bpy.context.object
camera.name = "Alex portrait camera"
target = Vector((0, -1.8, 2.0))
camera.rotation_euler = (target-camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 7.2
scene.camera = camera

# Animation: walk, accelerate, jump, land, run.
phase = 0.0
travel_y = 0.0
for f in range(START, END+1):
    if f <= 30:
        speed, run_mix = .022, 0.0
    elif f <= 66:
        t = (f-30)/36.0
        speed, run_mix = .022+.035*t, t
    elif f <= 90:
        speed, run_mix = 0.0, 1.0
    else:
        speed, run_mix = .052, 1.0

    travel_y -= speed
    phase += .29 + run_mix*.30

    jump_z = 0.0
    if 68 <= f <= 90:
        u = (f-68)/22.0
        jump_z = 1.05*4*u*(1-u)

    root.location = (0, travel_y, jump_z)
    root.keyframe_insert(data_path="location", frame=f)

    stride = (19+17*run_mix)
    left_swing = math.sin(phase)*stride
    right_swing = -left_swing

    for hip, knee, side in legs:
        swing = left_swing if side < 0 else right_swing
        knee_bend = max(0, math.sin(phase+(0 if side < 0 else math.pi))) * (12+24*run_mix)
        if 68 <= f <= 90:
            swing, knee_bend = -side*23, 34
        if 68 <= f <= 90:
            pass
        key_rot(hip, f, swing)
        key_rot(knee, f, -knee_bend)

    for shoulder, elbow, side in arms:
        leg_swing = left_swing if side < 0 else right_swing
        arm_swing = -leg_swing*.85
        elbow_bend = 8+run_mix*22
        if 68 <= f <= 90:
            arm_swing, elbow_bend = -side*42, 42
        key_rot(shoulder, f, arm_swing)
        key_rot(elbow, f, -elbow_bend)

    bounce = (.035+.035*run_mix)*(.5+.5*math.cos(2*phase))
    if 68 <= f <= 90:
        bounce = 0
    torso.location.z = 2.02+bounce
    torso.keyframe_insert(data_path="location", frame=f)

    if 20 <= f <= 35:
        head_turn, brow_raise = -7, .10
    elif 68 <= f <= 90:
        head_turn, brow_raise = 4, .13
    else:
        head_turn, brow_raise = 0, 0
    key_rot(head_pivot, f, head_turn)
    for brow in brows:
        # Brows are parented to the head pivot; this is their local Z.
        brow.location.z = .545+brow_raise
        brow.keyframe_insert(data_path="location", frame=f)

    camera.location.y = -13.5+travel_y
    camera.keyframe_insert(data_path="location", frame=f)

# Expressions
for f, expression in (
    (1, "neutral"), (21, "surprised"), (37, "neutral"),
    (68, "surprised"), (91, "smile")
):
    for name, obj in mouths.items():
        visible_key(obj, name == expression, f)

# Blinks
blink_frames = {15,16,17,43,44,45,83,84,85,108,109,110}
for eye in eyes:
    for f in range(START, END+1):
        eye.scale.z = .12 if f in blink_frames else 1.0
        eye.keyframe_insert(data_path="scale", frame=f)

# Render settings
scene.frame_start = START
scene.frame_end = END
scene.render.fps = FPS
scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.filepath = os.path.join(OUT, "frame_")
scene.render.use_file_extension = True
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# Workbench look
shade = scene.display.shading
shade.light = "STUDIO"
shade.studio_light = "paint.sl"
shade.color_type = "MATERIAL"
shade.show_shadows = True
shade.show_cavity = True
shade.cavity_type = "BOTH"
shade.curvature_ridge_factor = 1.25
shade.curvature_valley_factor = 1.0
shade.show_specular_highlight = True

# NOTE: No Action.fcurves access here. Blender 5 uses layered/slotted
# Actions, so the old fcurves loop caused the previous render failure.
# Blender's default Bezier interpolation is retained for keyed motion.

# Clean stale frames before rendering.
os.makedirs(OUT, exist_ok=True)
for filename in os.listdir(OUT):
    if filename.startswith("frame_") and filename.endswith(".png"):
        os.remove(os.path.join(OUT, filename))

scene.frame_set(START)
print("ALEX_V2_RENDER_STARTED", flush=True)
bpy.ops.render.render(animation=True)

frames = [
    n for n in os.listdir(OUT)
    if n.startswith("frame_") and n.endswith(".png")
]
if len(frames) != END:
    raise RuntimeError("Expected %d frames, found %d" % (END, len(frames)))
print("ALEX_V2_FRAMES_CREATED:", len(frames), flush=True)
    
