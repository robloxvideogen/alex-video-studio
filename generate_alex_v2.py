import bpy
import math
import os
from mathutils import Vector

# ============================================================
# ALEX VIDEO STUDIO V2
# Procedural block-character animation test
# 120 frames | 24 FPS | 720 x 1280 | Blender Workbench
# ============================================================

FRAME_START = 1
FRAME_END = 120
FPS = 24
WIDTH = 720
HEIGHT = 1280
FRAMES_DIR = os.environ.get("ALEX_FRAMES_DIR", "/tmp/alex_frames")

# ---------- RESET ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# ---------- MATERIALS ----------
def make_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (color[0], color[1], color[2], 1.0)
    return mat

BLUE = make_material("Alex | blue hoodie", (0.035, 0.12, 0.62))
BLUE_DARK = make_material("Hoodie cuffs", (0.018, 0.055, 0.28))
TROUSERS = make_material("Dark trousers", (0.025, 0.035, 0.075))
SKIN = make_material("Warm skin", (0.78, 0.50, 0.32))
HAIR = make_material("Dark brown hair", (0.075, 0.025, 0.009))
EYES = make_material("Eyes", (0.006, 0.008, 0.015))
MOUTH = make_material("Mouth", (0.16, 0.025, 0.025))
SHOES = make_material("Black shoes", (0.008, 0.012, 0.025))
FLOOR = make_material("Academy floor", (0.20, 0.24, 0.31))
WALL = make_material("Academy wall", (0.12, 0.16, 0.23))
GOLD = make_material("Academy trim", (0.78, 0.43, 0.07))
PURPLE = make_material("Void purple", (0.48, 0.025, 0.90))
PURPLE_DARK = make_material("Void particles", (0.20, 0.008, 0.42))

# ---------- OBJECT HELPERS ----------
def make_cube(name, location, dimensions, material, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("Rounded block edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def make_sphere(name, location, radius, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=12, radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

def make_empty(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.location = location
    if parent:
        keep_world_parent(obj, parent)
    return obj

def keep_world_parent(obj, parent):
    bpy.context.view_layer.update()
    world_matrix = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world_matrix
    bpy.context.view_layer.update()

def key_rotation(obj, frame, x=None, y=None, z=None):
    if x is not None:
        obj.rotation_euler.x = math.radians(x)
    if y is not None:
        obj.rotation_euler.y = math.radians(y)
    if z is not None:
        obj.rotation_euler.z = math.radians(z)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)

def set_visibility(obj, visible, frame):
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render", frame=frame)

# ---------- ENVIRONMENT ----------
make_cube("Wide academy floor", (0, 0, -0.20), (18, 30, 0.35), FLOOR, 0.04)
make_cube("Back academy wall", (0, 5.0, 3.4), (15, 0.35, 7.0), WALL, 0.04)
for x in (-5.2, -2.7, 2.7, 5.2):
    make_cube("Academy gold pillar", (x, 4.72, 2.75), (0.42, 0.45, 5.5), GOLD)
make_cube("Academy top trim", (0, 4.68, 5.55), (12.0, 0.48, 0.22), GOLD)

# ---------- ALEX ROOT AND BODY ----------
root = make_empty("ALEX_ROOT", (0, 0, 0))

torso = make_cube("Alex hoodie torso", (0, 0, 2.02), (1.02, 0.62, 1.12), BLUE)
keep_world_parent(torso, root)

neck = make_cube("Alex neck", (0, 0, 2.62), (0.30, 0.34, 0.25), SKIN)
keep_world_parent(neck, root)

# Head pivot lets the head look and react independently.
head_pivot = make_empty("Alex head pivot", (0, 0, 2.72), root)
head = make_cube("Alex head", (0, -0.015, 3.08), (0.84, 0.72, 0.78), SKIN)
hair_cap = make_cube("Alex hair cap", (0, -0.015, 3.49), (0.90, 0.77, 0.22), HAIR)
hair_fringe = make_cube("Alex front fringe", (0, -0.385, 3.39), (0.62, 0.08, 0.20), HAIR)
for obj in (head, hair_cap, hair_fringe):
    keep_world_parent(obj, head_pivot)

# Eyes, eyebrows and three switchable mouth shapes.
eye_objects = []
brow_objects = []
for side, label in ((-1, "left"), (1, "right")):
    eye = make_cube("Alex " + label + " eye", (side * 0.19, -0.382, 3.10),
                    (0.095, 0.045, 0.115), EYES, 0.008)
    keep_world_parent(eye, head_pivot)
    eye_objects.append(eye)

    brow = make_cube("Alex " + label + " eyebrow", (side * 0.19, -0.405, 3.265),
                     (0.16, 0.055, 0.045), HAIR, 0.008)
    keep_world_parent(brow, head_pivot)
    brow_objects.append(brow)

mouth_neutral = make_cube("Mouth neutral", (0, -0.382, 2.91), (0.19, 0.045, 0.035), MOUTH, 0.006)
mouth_surprised = make_cube("Mouth surprised", (0, -0.385, 2.91), (0.105, 0.045, 0.15), MOUTH, 0.012)
mouth_smile = make_cube("Mouth smile", (0, -0.385, 2.895), (0.22, 0.045, 0.045), MOUTH, 0.012)
for obj in (mouth_neutral, mouth_surprised, mouth_smile):
    keep_world_parent(obj, head_pivot)

# ---------- ARMS: SHOULDER -> ELBOW -> HAND ----------
arms = []
for side, label in ((-1, "Left"), (1, "Right")):
    shoulder = make_empty("Alex " + label + " shoulder", (side * 0.53, 0, 2.42), root)

    upper = make_cube("Alex " + label + " upper arm",
                      (side * 0.58, 0, 2.06), (0.39, 0.48, 0.78), BLUE)
    keep_world_parent(upper, shoulder)

    elbow = make_empty("Alex " + label + " elbow", (side * 0.58, 0, 1.68), shoulder)
    lower = make_cube("Alex " + label + " forearm",
                      (side * 0.58, 0, 1.40), (0.34, 0.43, 0.62), BLUE_DARK)
    keep_world_parent(lower, elbow)

    hand = make_cube("Alex " + label + " hand",
                     (side * 0.58, -0.01, 1.08), (0.29, 0.34, 0.27), SKIN)
    keep_world_parent(hand, elbow)
    arms.append((shoulder, elbow, side))

# ---------- LEGS: HIP -> KNEE -> ANKLE ----------
legs = []
for side, label in ((-1, "Left"), (1, "Right")):
    hip = make_empty("Alex " + label + " hip", (side * 0.255, 0, 1.52), root)

    thigh = make_cube("Alex " + label + " thigh",
                      (side * 0.255, 0, 1.16), (0.43, 0.50, 0.76), TROUSERS)
    keep_world_parent(thigh, hip)

    knee = make_empty("Alex " + label + " knee", (side * 0.255, 0, 0.78), hip)
    shin = make_cube("Alex " + label + " shin",
                     (side * 0.255, 0, 0.43), (0.39, 0.46, 0.70), TROUSERS)
    keep_world_parent(shin, knee)

    ankle = make_empty("Alex " + label + " ankle", (side * 0.255, 0, 0.08), knee)
    shoe = make_cube("Alex " + label + " shoe",
                     (side * 0.255, -0.15, 0.06), (0.44, 0.72, 0.25), SHOES)
    keep_world_parent(shoe, ankle)
    legs.append((hip, knee, ankle, side))

# ---------- VOID ORB AND PARTICLES ----------
orb = make_sphere("Purple void orb", (-1.55, -0.35, 2.65), 0.40, PURPLE)
for frame, factor in ((1, 0.85), (28, 1.05), (55, 0.90), (82, 1.18), (120, 0.95)):
    orb.scale = (factor, factor, factor)
    orb.keyframe_insert(data_path="scale", frame=frame)

for i in range(8):
    angle = math.tau * i / 8
    particle = make_sphere(
        "Void particle %02d" % i,
        (-1.55 + math.cos(angle) * 0.66, -0.35, 2.65 + math.sin(angle) * 0.66),
        0.065, PURPLE_DARK
    )
    for frame in range(1, FRAME_END + 1):
        a = angle + (frame - 1) * 0.035
        particle.location.x = -1.55 + math.cos(a) * 0.66
        particle.location.z = 2.65 + math.sin(a) * 0.66
        particle.keyframe_insert(data_path="location", frame=frame)

# ---------- CAMERA ----------
bpy.ops.object.camera_add(location=(4.3, -13.5, 5.1))
camera = bpy.context.object
camera.name = "Alex portrait camera"
look_at = Vector((0, -1.8, 2.0))
camera.rotation_euler = (look_at - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 7.2
scene.camera = camera

# ---------- ANIMATION ----------
# Walk first, accelerate into a run, jump, land, then continue running.
phase = 0.0
travel_y = 0.0

for frame in range(FRAME_START, FRAME_END + 1):
    if frame <= 30:
        speed = 0.022
        gait_amp = 1.0
        run_mix = 0.0
    elif frame <= 66:
        t = (frame - 30) / 36.0
        speed = 0.022 + 0.035 * t
        gait_amp = 1.0
        run_mix = t
    elif frame <= 90:
        speed = 0.0
        gait_amp = 0.0
        run_mix = 1.0
    else:
        speed = 0.052
        gait_amp = 1.0
        run_mix = 1.0

    travel_y -= speed
    phase += 0.29 + run_mix * 0.30

    # Jump arc: smooth rise and fall.
    jump_z = 0.0
    if 68 <= frame <= 90:
        u = (frame - 68) / 22.0
        jump_z = 1.05 * 4.0 * u * (1.0 - u)

    root.location = (0, travel_y, jump_z)
    root.keyframe_insert(data_path="location", frame=frame)

    # Alternating hips and opposite arm swing.
    stride = (19.0 + 17.0 * run_mix) * gait_amp
    left_swing = math.sin(phase) * stride
    right_swing = -left_swing

    for hip, knee, ankle, side in legs:
        swing = left_swing if side < 0 else right_swing
        knee_bend = max(0.0, math.sin(phase + (0 if side < 0 else math.pi))) * (12 + 24 * run_mix)
        if 68 <= frame <= 90:
            swing = -side * 23.0
            knee_bend = 34.0
        if frame > 90:
            recovery = min(1.0, (frame - 90) / 8.0)
            swing *= recovery
            knee_bend *= recovery

        key_rotation(hip, frame, x=swing)
        key_rotation(knee, frame, x=-knee_bend)
        key_rotation(ankle, frame, x=-swing * 0.20)

    for shoulder, elbow, side in arms:
        leg_swing = left_swing if side < 0 else right_swing
        arm_swing = -leg_swing * 0.85
        elbow_bend = 8.0 + run_mix * 22.0
        if 68 <= frame <= 90:
            arm_swing = -side * 42.0
            elbow_bend = 42.0
        key_rotation(shoulder, frame, x=arm_swing)
        key_rotation(elbow, frame, x=-elbow_bend)

    # Small torso bounce, reduced during the jump.
    bounce = (0.035 + 0.035 * run_mix) * (0.5 + 0.5 * math.cos(2 * phase))
    if 68 <= frame <= 90:
        bounce = 0.0
    torso.location.z = 2.02 + bounce
    torso.keyframe_insert(data_path="location", frame=frame)

    # Head reaction and eyebrow pose.
    if 20 <= frame <= 35:
        head_turn = -7.0
        brow_raise = 0.10
    elif 68 <= frame <= 90:
        head_turn = 4.0
        brow_raise = 0.13
    else:
        head_turn = 0.0
        brow_raise = 0.0

    key_rotation(head_pivot, frame, z=head_turn)
    for brow in brow_objects:
        brow.location.z = 0.545 + brow_raise  # local height relative to head pivot
        brow.keyframe_insert(data_path="location", frame=frame)

    # Camera tracks Alex's forward movement while retaining framing.
    camera.location.y = -13.5 + travel_y
    camera.keyframe_insert(data_path="location", frame=frame)

# ---------- EXPRESSIONS ----------
# Mouth changes are keyed at expression boundaries.
for obj in (mouth_neutral, mouth_surprised, mouth_smile):
    set_visibility(obj, False, 1)

for frame, active in (
    (1, mouth_neutral),
    (21, mouth_surprised),
    (37, mouth_neutral),
    (68, mouth_surprised),
    (91, mouth_smile),
):
    for obj in (mouth_neutral, mouth_surprised, mouth_smile):
        set_visibility(obj, obj == active, frame)

# Blink by briefly compressing both eyes vertically.
blink_frames = (15, 16, 17, 43, 44, 45, 83, 84, 85, 108, 109, 110)
for eye in eye_objects:
    for frame in range(1, FRAME_END + 1):
        eye.scale.z = 0.12 if frame in blink_frames else 1.0
        eye.keyframe_insert(data_path="scale", frame=frame)

# ---------- RENDER SETTINGS ----------
scene.frame_start = FRAME_START
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.filepath = os.path.join(FRAMES_DIR, "frame_")
scene.render.use_file_extension = True
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# Workbench presentation settings.
shading = scene.display.shading
shading.light = "STUDIO"
shading.studio_light = "paint.sl"
shading.color_type = "MATERIAL"
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = "BOTH"
shading.curvature_ridge_factor = 1.25
shading.curvature_valley_factor = 1.0
shading.show_specular_highlight = True

# Set linear interpolation for smooth frame-to-frame motion.
for obj in scene.objects:
    if obj.animation_data and obj.animation_data.action:
        for curve in obj.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"

# Remove old frames so an earlier render cannot be mistaken for this one.
os.makedirs(FRAMES_DIR, exist_ok=True)
for filename in os.listdir(FRAMES_DIR):
    if filename.startswith("frame_") and filename.endswith(".png"):
        os.remove(os.path.join(FRAMES_DIR, filename))

scene.frame_set(FRAME_START)
print("ALEX_V2_RENDER_STARTED")
bpy.ops.render.render(animation=True)

rendered_frames = [
    name for name in os.listdir(FRAMES_DIR)
    if name.startswith("frame_") and name.endswith(".png")
]
if len(rendered_frames) != FRAME_END:
    raise RuntimeError(
        "Expected %d frames, but found %d" % (FRAME_END, len(rendered_frames))
    )
print("ALEX_V2_FRAMES_CREATED:", len(rendered_frames))
