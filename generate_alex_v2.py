import bpy
import math
import os
from mathutils import Vector

# ALEX VIDEO STUDIO V2 - FINAL BASE RENDER
# Blender 5.x | Workbench | 120 frames | 24 FPS | 720x1280
#
# This creates a silent animation test. Narration, dialogue audio,
# lip-sync, subtitles, and story editing are not included yet.

START_FRAME = 1
END_FRAME = 120
FPS = 24
WIDTH = 720
HEIGHT = 1280
OUTPUT_DIR = os.environ.get("ALEX_FRAMES_DIR", "/tmp/alex_frames")


# ---------------------------------------------------------------------
# Scene reset and safe helpers
# ---------------------------------------------------------------------

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"


def make_material(name, color):
    material = bpy.data.materials.new(name=name)
    material.diffuse_color = (*color, 1.0)
    return material


def make_cube(name, location, dimensions, material, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(material)

    if bevel > 0:
        bevel_mod = obj.modifiers.new("Soft block edges", "BEVEL")
        bevel_mod.width = bevel
        bevel_mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    return obj


def make_sphere(name, location, radius, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20,
        ring_count=12,
        radius=radius,
        location=location,
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj


def parent_keep_world(obj, parent):
    """Parent an object without changing its current world-space position."""
    bpy.context.view_layer.update()
    world_matrix = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world_matrix
    bpy.context.view_layer.update()


def make_empty(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.location = location
    if parent is not None:
        parent_keep_world(obj, parent)
    return obj


def key_rotation_x(obj, frame, degrees):
    obj.rotation_euler.x = math.radians(degrees)
    obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def key_visibility(obj, visible, frame):
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render", frame=frame)


# ---------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------

BLUE = make_material("Alex blue hoodie", (0.035, 0.12, 0.62))
BLUE_DARK = make_material("Hoodie cuffs", (0.018, 0.055, 0.28))
PANTS = make_material("Dark trousers", (0.025, 0.035, 0.075))
SKIN = make_material("Warm skin", (0.78, 0.50, 0.32))
HAIR = make_material("Dark brown hair", (0.075, 0.025, 0.009))
EYES = make_material("Eyes", (0.006, 0.008, 0.015))
MOUTH = make_material("Mouth", (0.16, 0.025, 0.025))
SHOES = make_material("Shoes", (0.008, 0.012, 0.025))
FLOOR = make_material("Academy floor", (0.20, 0.24, 0.31))
WALL = make_material("Academy wall", (0.12, 0.16, 0.23))
GOLD = make_material("Academy trim", (0.78, 0.43, 0.07))
PURPLE = make_material("Void purple", (0.48, 0.025, 0.90))
PURPLE_DARK = make_material("Void particles", (0.20, 0.008, 0.42))


# ---------------------------------------------------------------------
# Academy environment
# ---------------------------------------------------------------------

make_cube("Floor", (0, 0, -0.20), (18, 30, 0.35), FLOOR, 0.04)
make_cube("Back wall", (0, 5, 3.4), (15, 0.35, 7), WALL, 0.04)

for x_pos in (-5.2, -2.7, 2.7, 5.2):
    make_cube(
        "Gold pillar",
        (x_pos, 4.72, 2.75),
        (0.42, 0.45, 5.5),
        GOLD,
    )

make_cube("Top trim", (0, 4.68, 5.55), (12, 0.48, 0.22), GOLD)


# ---------------------------------------------------------------------
# Alex character and rig
# ---------------------------------------------------------------------

root = make_empty("ALEX_ROOT", (0, 0, 0))

torso = make_cube(
    "Blue hoodie torso", (0, 0, 2.02), (1.02, 0.62, 1.12), BLUE
)
parent_keep_world(torso, root)

neck = make_cube("Neck", (0, 0, 2.62), (0.30, 0.34, 0.25), SKIN)
parent_keep_world(neck, root)

head_pivot = make_empty("Head pivot", (0, 0, 2.72), root)

head_parts = (
    make_cube("Head", (0, -0.015, 3.08), (0.84, 0.72, 0.78), SKIN),
    make_cube("Hair cap", (0, -0.015, 3.49), (0.90, 0.77, 0.22), HAIR),
    make_cube("Front fringe", (0, -0.385, 3.39), (0.62, 0.08, 0.20), HAIR),
)

for part in head_parts:
    parent_keep_world(part, head_pivot)

eyes = []
eyebrows = []

for side, label in ((-1, "left"), (1, "right")):
    eye = make_cube(
        label + " eye",
        (side * 0.19, -0.382, 3.10),
        (0.095, 0.045, 0.115),
        EYES,
        0.008,
    )
    parent_keep_world(eye, head_pivot)
    eyes.append(eye)

    brow = make_cube(
        label + " eyebrow",
        (side * 0.19, -0.405, 3.265),
        (0.16, 0.055, 0.045),
        HAIR,
        0.008,
    )
    parent_keep_world(brow, head_pivot)
    eyebrows.append(brow)

mouths = {
    "neutral": make_cube(
        "Mouth neutral", (0, -0.382, 2.91),
        (0.19, 0.045, 0.035), MOUTH, 0.006
    ),
    "surprised": make_cube(
        "Mouth surprised", (0, -0.385, 2.91),
        (0.105, 0.045, 0.15), MOUTH, 0.012
    ),
    "smile": make_cube(
        "Mouth smile", (0, -0.385, 2.895),
        (0.22, 0.045, 0.045), MOUTH, 0.012
    ),
}

# Parent each mouth and show the neutral expression at the opening frame.
for expression_name, mouth_obj in mouths.items():
    parent_keep_world(mouth_obj, head_pivot)
    key_visibility(
        mouth_obj,
        expression_name == "neutral",
        START_FRAME,
    )

# Arms: shoulder pivots drive upper arms; elbow pivots drive forearms/hands.
arms = []

for side, label in ((-1, "Left"), (1, "Right")):
    shoulder = make_empty(
        label + " shoulder", (side * 0.53, 0, 2.42), root
    )

    upper_arm = make_cube(
        label + " upper arm",
        (side * 0.58, 0, 2.06),
        (0.39, 0.48, 0.78),
        BLUE,
    )
    parent_keep_world(upper_arm, shoulder)

    elbow = make_empty(
        label + " elbow", (side * 0.58, 0, 1.68), shoulder
    )

    forearm = make_cube(
        label + " forearm",
        (side * 0.58, 0, 1.40),
        (0.34, 0.43, 0.62),
        BLUE_DARK,
    )
    hand = make_cube(
        label + " hand",
        (side * 0.58, -0.01, 1.08),
        (0.29, 0.34, 0.27),
        SKIN,
    )

    parent_keep_world(forearm, elbow)
    parent_keep_world(hand, elbow)
    arms.append((shoulder, elbow, side))


# Legs: hip pivots drive thighs; knee pivots drive shins and shoes.
legs = []

for side, label in ((-1, "Left"), (1, "Right")):
    hip = make_empty(
        label + " hip", (side * 0.255, 0, 1.52), root
    )

    thigh = make_cube(
        label + " thigh",
        (side * 0.255, 0, 1.16),
        (0.43, 0.50, 0.76),
        PANTS,
    )
    parent_keep_world(thigh, hip)

    knee = make_empty(
        label + " knee", (side * 0.255, 0, 0.78), hip
    )

    shin = make_cube(
        label + " shin",
        (side * 0.255, 0, 0.43),
        (0.39, 0.46, 0.70),
        PANTS,
    )
    shoe = make_cube(
        label + " shoe",
        (side * 0.255, -0.15, 0.06),
        (0.44, 0.72, 0.25),
        SHOES,
    )

    parent_keep_world(shin, knee)
    parent_keep_world(shoe, knee)
    legs.append((hip, knee, side))


# ---------------------------------------------------------------------
# Purple orb and orbiting particles
# ---------------------------------------------------------------------

orb = make_sphere(
    "Purple void orb", (-1.55, -0.35, 2.65), 0.40, PURPLE
)

for frame, scale_factor in (
    (1, 0.85),
    (28, 1.05),
    (55, 0.90),
    (82, 1.18),
    (120, 0.95),
):
    orb.scale = (scale_factor, scale_factor, scale_factor)
    orb.keyframe_insert(data_path="scale", frame=frame)

for particle_index in range(8):
    start_angle = math.tau * particle_index / 8
    particle = make_sphere(
        "Void particle %02d" % particle_index,
        (
            -1.55 + math.cos(start_angle) * 0.66,
            -0.35,
            2.65 + math.sin(start_angle) * 0.66,
        ),
        0.065,
        PURPLE_DARK,
    )

    for frame in range(START_FRAME, END_FRAME + 1):
        angle = start_angle + (frame - 1) * 0.035
        particle.location.x = -1.55 + math.cos(angle) * 0.66
        particle.location.z = 2.65 + math.sin(angle) * 0.66
        particle.keyframe_insert(data_path="location", frame=frame)


# ---------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------

bpy.ops.object.camera_add(location=(4.3, -13.5, 5.1))
camera = bpy.context.object
camera.name = "Alex portrait camera"

camera_target = Vector((0, -1.8, 2.0))
camera.rotation_euler = (
    camera_target - camera.location
).to_track_quat("-Z", "Y").to_euler()

camera.data.type = "ORTHO"
camera.data.ortho_scale = 5.2
scene.camera = camera


# ---------------------------------------------------------------------
# Animation: walk, accelerate, jump, land, and run
# ---------------------------------------------------------------------

phase = 0.0
travel_y = 0.0

for frame in range(START_FRAME, END_FRAME + 1):
    if frame <= 30:
        speed = 0.022
        run_mix = 0.0
    elif frame <= 66:
        blend = (frame - 30) / 36.0
        speed = 0.022 + 0.035 * blend
        run_mix = blend
    elif frame <= 90:
        speed = 0.0
        run_mix = 1.0
    else:
        speed = 0.052
        run_mix = 1.0

    travel_y -= speed
    phase += 0.29 + run_mix * 0.30

    jump_height = 0.0
    if 68 <= frame <= 90:
        jump_progress = (frame - 68) / 22.0
        jump_height = 1.05 * 4 * jump_progress * (1 - jump_progress)

    root.location = (0, travel_y, jump_height)
    root.keyframe_insert(data_path="location", frame=frame)

    stride_degrees = 19 + 17 * run_mix
    left_swing = math.sin(phase) * stride_degrees
    right_swing = -left_swing

    for hip, knee, side in legs:
        swing = left_swing if side < 0 else right_swing
        knee_bend = (
            max(
                0,
                math.sin(phase + (0 if side < 0 else math.pi)),
            )
            * (12 + 24 * run_mix)
        )

        if 68 <= frame <= 90:
            swing = -side * 23
            knee_bend = 34

        key_rotation_x(hip, frame, swing)
        key_rotation_x(knee, frame, -knee_bend)

    for shoulder, elbow, side in arms:
        leg_swing = left_swing if side < 0 else right_swing
        arm_swing = -leg_swing * 0.85
        elbow_bend = 8 + run_mix * 22

        if 68 <= frame <= 90:
            arm_swing = -side * 42
            elbow_bend = 42

        key_rotation_x(shoulder, frame, arm_swing)
        key_rotation_x(elbow, frame, -elbow_bend)

    body_bounce = (
        (0.035 + 0.035 * run_mix)
        * (0.5 + 0.5 * math.cos(2 * phase))
    )

    if 68 <= frame <= 90:
        body_bounce = 0.0

    torso.location.z = 2.02 + body_bounce
    torso.keyframe_insert(data_path="location", frame=frame)

    if 20 <= frame <= 35:
        head_turn = -7
        eyebrow_raise = 0.10
    elif 68 <= frame <= 90:
        head_turn = 4
        eyebrow_raise = 0.13
    else:
        head_turn = 0
        eyebrow_raise = 0

    key_rotation_x(head_pivot, frame, head_turn)

    for brow in eyebrows:
        # The head pivot is at z=2.72; the original brow local z is 0.545.
        brow.location.z = 0.545 + eyebrow_raise
        brow.keyframe_insert(data_path="location", frame=frame)

    camera.location.y = -13.5 + travel_y
    camera.keyframe_insert(data_path="location", frame=frame)


# ---------------------------------------------------------------------
# Facial expressions and blinking
# ---------------------------------------------------------------------

expression_keys = (
    (1, "neutral"),
    (21, "surprised"),
    (37, "neutral"),
    (68, "surprised"),
    (91, "smile"),
)

for frame, active_expression in expression_keys:
    for expression_name, mouth_obj in mouths.items():
        key_visibility(
            mouth_obj,
            expression_name == active_expression,
            frame,
        )

blink_frames = {
    15, 16, 17,
    43, 44, 45,
    83, 84, 85,
    108, 109, 110,
}

for eye in eyes:
    for frame in range(START_FRAME, END_FRAME + 1):
        eye.scale.z = 0.12 if frame in blink_frames else 1.0
        eye.keyframe_insert(data_path="scale", frame=frame)


# ---------------------------------------------------------------------
# Render configuration - Blender 5.x compatible image output
# ---------------------------------------------------------------------

scene.frame_start = START_FRAME
scene.frame_end = END_FRAME
scene.render.fps = FPS
scene.render.resolution_x = WIDTH
scene.render.resolution_y = HEIGHT
scene.render.resolution_percentage = 100

# Blender 5 requires media_type to be selected before file_format.
image_settings = scene.render.image_settings
image_settings.media_type = "IMAGE"
image_settings.file_format = "PNG"
image_settings.color_mode = "RGB"
image_settings.color_depth = "8"

scene.render.filepath = os.path.join(OUTPUT_DIR, "frame_")
scene.render.use_file_extension = True

# Avoid version-dependent color-management enum names. Keep Blender's
# supported defaults and only set the numeric exposure/gamma controls.
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0

# Workbench settings use the documented Blender 5.x values.
shading = scene.display.shading
shading.light = "STUDIO"
shading.studio_light = "DEFAULT"
shading.color_type = "MATERIAL"
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = "BOTH"
shading.curvature_ridge_factor = 1.25
shading.curvature_valley_factor = 1.0
shading.show_specular_highlight = True


# ---------------------------------------------------------------------
# Output directory, render, and verification
# ---------------------------------------------------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)

for filename in os.listdir(OUTPUT_DIR):
    if filename.startswith("frame_") and filename.endswith(".png"):
        os.remove(os.path.join(OUTPUT_DIR, filename))

scene.frame_set(START_FRAME)

print("BLENDER_VERSION:", bpy.app.version_string, flush=True)
print("ALEX_V2_RENDER_STARTED", flush=True)
print("OUTPUT_DIR:", OUTPUT_DIR, flush=True)

bpy.ops.render.render(animation=True)

rendered_frames = [
    filename
    for filename in os.listdir(OUTPUT_DIR)
    if filename.startswith("frame_") and filename.endswith(".png")
]

rendered_frames.sort()

if len(rendered_frames) != END_FRAME:
    raise RuntimeError(
        "Expected %d PNG frames, but found %d"
        % (END_FRAME, len(rendered_frames))
    )

expected_first = "frame_%04d.png" % START_FRAME
expected_last = "frame_%04d.png" % END_FRAME

if expected_first not in rendered_frames:
    raise RuntimeError("First frame is missing: " + expected_first)

if expected_last not in rendered_frames:
    raise RuntimeError("Last frame is missing: " + expected_last)

print("ALEX_V2_FRAMES_CREATED:", len(rendered_frames), flush=True)
print("ALEX_V2_RENDER_COMPLETE", flush=True)
