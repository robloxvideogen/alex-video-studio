
import bpy
import math
import os
from mathutils import Vector

# ALEX VIDEO STUDIO - CONNECTED CHARACTER WALK TEST
FRAME_END = 120
FPS = 24
FRAMES_DIR = "/tmp/alex_frames"

# Clear scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# Visual settings
scene.display.shading.light = "STUDIO"
scene.display.shading.studio_light = "paint.sl"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "BOTH"
scene.display.shading.curvature_ridge_factor = 1.4
scene.display.shading.curvature_valley_factor = 1.0

def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    return mat

BLUE = material("Alex blue shirt", (0.035, 0.12, 0.65))
DARK = material("Dark trousers", (0.025, 0.035, 0.075))
SKIN = material("Alex skin", (0.78, 0.52, 0.34))
HAIR = material("Brown hair", (0.10, 0.035, 0.012))
BLACK = material("Eyes and shoes", (0.008, 0.008, 0.012))
GOLD = material("Academy gold", (0.85, 0.48, 0.06))
STONE = material("Academy stone", (0.18, 0.22, 0.30))
PURPLE = material("Void purple", (0.55, 0.02, 0.95))
PURPLE_DARK = material("Void particles", (0.25, 0.01, 0.55))

def cube(name, location, dimensions, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(mat)

    if bevel:
        mod = obj.modifiers.new("Soft block edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    return obj

def sphere(name, location, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=12,
        radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

def make_joint(name, location, parent=None):
    joint = bpy.data.objects.new(name, None)
    scene.collection.objects.link(joint)
    joint.location = location
    if parent:
        joint.parent = parent
        joint.matrix_parent_inverse = parent.matrix_world.inverted()
    return joint

def attach(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world

def animate_axis(obj, axis, values):
    for frame, degrees in values:
        obj.rotation_euler[axis] = math.radians(degrees)
        obj.keyframe_insert(
            data_path="rotation_euler", frame=frame
        )

# ACADEMY ENVIRONMENT
cube("Academy floor", (0, 0, -0.18), (18, 18, 0.3), STONE)
cube("Academy back wall", (0, 4, 3.5), (15, 0.3, 7), STONE)

for x in [-5, -2.5, 2.5, 5]:
    cube("Golden academy pillar", (x, 3.65, 2.8),
         (0.5, 0.55, 5.6), GOLD)

cube("Academy upper trim", (0, 3.6, 5.5),
     (12, 0.5, 0.25), GOLD)

# CHARACTER ROOT
root = make_joint("ALEX CHARACTER ROOT", (0, 0, 0))

# TORSO
torso = cube(
    "Alex connected torso",
    (0, 0, 2.05),
    (1.05, 0.62, 1.25),
    BLUE
)
attach(torso, root)

# NECK - mostly hidden inside head and torso
neck = cube(
    "Alex neck",
    (0, 0, 2.67),
    (0.32, 0.38, 0.28),
    SKIN
)
attach(neck, root)

# HEAD JOINT
head_joint = make_joint(
    "Alex head joint", (0, 0, 2.85), root
)

head = cube(
    "Alex head",
    (0, -0.015, 3.12),
    (0.86, 0.74, 0.86),
    SKIN
)

hair = cube(
    "Alex hair",
    (0, -0.015, 3.56),
    (0.92, 0.78, 0.22),
    HAIR
)

left_eye = cube(
    "Alex left eye",
    (-0.19, -0.397, 3.18),
    (0.09, 0.045, 0.11),
    BLACK, 0.008
)

right_eye = cube(
    "Alex right eye",
    (0.19, -0.397, 3.18),
    (0.09, 0.045, 0.11),
    BLACK, 0.008
)

for obj in [head, hair, left_eye, right_eye]:
    attach(obj, head_joint)

# SHOULDERS AND ARMS
arm_joints = []

for side, label in [(-1, "Left"), (1, "Right")]:
    shoulder = make_joint(
        "Alex " + label + " shoulder",
        (side * 0.46, 0, 2.43),
        root
    )

    arm = cube(
        "Alex " + label + " connected arm",
        (side * 0.55, 0, 1.98),
        (0.43, 0.54, 0.98),
        BLUE
    )
    attach(arm, shoulder)
    arm_joints.append((shoulder, side))

# HIPS, LEGS AND SHOES
leg_joints = []

for side, label in [(-1, "Left"), (1, "Right")]:
    hip = make_joint(
        "Alex " + label + " hip",
        (side * 0.25, 0, 1.53),
        root
    )

    leg = cube(
        "Alex " + label + " connected leg",
        (side * 0.25, 0, 0.96),
        (0.48, 0.54, 1.12),
        DARK
    )

    shoe = cube(
        "Alex " + label + " shoe",
        (side * 0.25, -0.15, 0.36),
        (0.50, 0.76, 0.28),
        BLACK
    )

    attach(leg, hip)
    attach(shoe, hip)
    leg_joints.append((hip, side))

# WALK CYCLE
# Alex faces toward negative Y.
# Legs and arms swing in opposite directions.
gait = [
    (1, 24),
    (7, 0),
    (13, -24),
    (19, 0),
    (25, 24),
    (31, 0),
    (37, -24),
    (43, 0),
    (49, 24),
    (55, 0),
    (61, -24),
    (67, 0),
    (73, 24),
    (79, 0),
    (85, -24),
    (91, 0),
    (97, 24),
    (103, 0),
    (109, -24),
    (115, 0),
    (120, 20)
]

for joint, side in leg_joints:
    animate_axis(
        joint, 0,
        [(frame, angle * side) for frame, angle in gait]
    )

for joint, side in arm_joints:
    animate_axis(
        joint, 0,
        [(frame, -angle * side * 0.85)
         for frame, angle in gait]
    )

# HEAD LOOKS AROUND
animate_axis(
    head_joint, 2,
    [(1, 0), (30, -5), (60, 5), (90, -4), (120, 0)]
)

animate_axis(
    head_joint, 0,
    [(1, 0), (40, 3), (80, -3), (120, 0)]
)

# FORWARD WALK + BODY BOUNCE
# The root moves forward along negative Y.
for frame in range(1, FRAME_END + 1):
    progress = (frame - 1) / (FRAME_END - 1)

    root.location.x = 0
    root.location.y = -2.2 * progress
    root.location.z = 0.045 * (1 + math.cos(
        math.tau * (frame - 1) / 24
    ))

    root.keyframe_insert(
        data_path="location", frame=frame
    )

# PURPLE VOID ORB
orb = sphere(
    "Awakening purple orb",
    (-1.65, -0.55, 2.8),
    0.48,
    PURPLE
)

for frame, scale in [
    (1, 1.0), (30, 1.25), (60, 0.82),
    (90, 1.15), (120, 1.0)
]:
    orb.scale = (scale, scale, scale)
    orb.keyframe_insert(data_path="scale", frame=frame)

# ORBITING PURPLE PARTICLES
for i in range(8):
    angle = math.tau * i / 8

    particle = sphere(
        "Void particle",
        (-1.65 + math.cos(angle) * 0.78,
         -0.55,
         2.8 + math.sin(angle) * 0.78),
        0.075,
        PURPLE_DARK
    )

    particle.keyframe_insert(
        data_path="location", frame=1
    )

    particle.location.x = (
        -1.65 + math.cos(angle + 1.2) * 0.78
    )
    particle.location.z = (
        2.8 + math.sin(angle + 1.2) * 0.78
    )

    particle.keyframe_insert(
        data_path="location", frame=120
    )

# CAMERA
bpy.ops.object.camera_add(location=(7.8, -15.5, 7.2))
camera = bpy.context.object
camera.name = "Alex camera"

target = Vector((-0.15, -0.7, 2.3))
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 9.0
scene.camera = camera

# RENDER SETTINGS
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100

scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.filepath = os.path.join(
    FRAMES_DIR, "frame_"
)
scene.render.use_file_extension = True

scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# RENDER ANIMATION
os.makedirs(FRAMES_DIR, exist_ok=True)
scene.frame_set(1)

print("ALEX_CONNECTED_WALK_STARTED")
bpy.ops.render.render(animation=True)

frames = [
    name for name in os.listdir(FRAMES_DIR)
    if name.startswith("frame_") and name.endswith(".png")
]

if len(frames) != FRAME_END:
    raise RuntimeError(
        "Expected %d frames, found %d" %
        (FRAME_END, len(frames))
    )

print("ALEX_FRAMES_CREATED:", len(frames))
