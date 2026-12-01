
import bpy
import math
import os
from mathutils import Vector

# Alex Video Studio - animated blocky character test
FRAME_END = 120
FPS = 24
FRAMES_DIR = "/tmp/alex_frames"

# Reset scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# Workbench graphics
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

def cube(name, location, dimensions, mat, bevel=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(mat)

    if bevel:
        modifier = obj.modifiers.new("Rounded block edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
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

def empty(name, location):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.location = location
    return obj

def attach_keep_world(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world

def animate_rotation(obj, axis, values):
    for frame, degrees in values:
        obj.rotation_euler[axis] = math.radians(degrees)
        obj.keyframe_insert(
            data_path="rotation_euler", frame=frame
        )

# Academy environment
cube("Academy floor", (0, 0, -0.18), (15, 13, 0.3), STONE, 0.02)
cube("Academy back wall", (0, 4, 3.5), (15, 0.3, 7), STONE, 0.02)

for x in [-5, -2.5, 2.5, 5]:
    cube("Golden academy pillar", (x, 3.65, 2.8),
         (0.5, 0.55, 5.6), GOLD)

cube("Academy upper trim", (0, 3.6, 5.5),
     (12, 0.5, 0.25), GOLD)

# Character root: moves the complete character
root = empty("ALEX - character root", (0, 0, 0))

# Torso
torso = cube("Alex blue torso", (0, 0, 2.0),
             (1.0, 0.55, 1.25), BLUE)
attach_keep_world(torso, root)

# Head pivot and head
head_pivot = empty("Alex head joint", (0, -0.02, 3.05))
attach_keep_world(head_pivot, root)

head = cube("Alex head", (0, -0.02, 3.05),
            (0.85, 0.7, 0.85), SKIN)
hair = cube("Alex hair", (0, -0.02, 3.51),
            (0.9, 0.74, 0.22), HAIR)

left_eye = cube("Left eye", (-0.19, -0.38, 3.12),
                (0.09, 0.045, 0.11), BLACK, 0.01)
right_eye = cube("Right eye", (0.19, -0.38, 3.12),
                 (0.09, 0.045, 0.11), BLACK, 0.01)

for obj in [head, hair, left_eye, right_eye]:
    attach_keep_world(obj, head_pivot)

# Arms with shoulder joints
arm_joints = []

for side, label in [(-1, "Left"), (1, "Right")]:
    shoulder = empty(
        "Alex " + label + " shoulder",
        (side * 0.53, 0, 2.5)
    )
    attach_keep_world(shoulder, root)

    arm = cube(
        "Alex " + label + " arm",
        (side * 0.68, 0, 2.0),
        (0.32, 0.42, 1.0), BLUE
    )
    attach_keep_world(arm, shoulder)
    arm_joints.append((shoulder, side))

# Legs with hip joints and attached shoes
leg_joints = []

for side, label in [(-1, "Left"), (1, "Right")]:
    hip = empty(
        "Alex " + label + " hip",
        (side * 0.25, 0, 1.65)
    )
    attach_keep_world(hip, root)

    leg = cube(
        "Alex " + label + " leg",
        (side * 0.25, 0, 1.15),
        (0.38, 0.45, 1.0), DARK
    )

    shoe = cube(
        "Alex " + label + " shoe",
        (side * 0.25, -0.12, 0.55),
        (0.45, 0.65, 0.25), BLACK
    )

    attach_keep_world(leg, hip)
    attach_keep_world(shoe, hip)
    leg_joints.append((hip, side))

# Full-body walking animation
walk_frames = [
    (1, 22),
    (16, -22),
    (31, 22),
    (46, -22),
    (61, 22),
    (76, -22),
    (91, 22),
    (106, -22),
    (120, 22)
]

for joint, side in leg_joints:
    animate_rotation(
        joint, 1,
        [(frame, angle * side) for frame, angle in walk_frames]
    )

for joint, side in arm_joints:
    animate_rotation(
        joint, 1,
        [(frame, -angle * side * 0.8)
         for frame, angle in walk_frames]
    )

# Body bounce and slight turning
for frame, height in [
    (1, 0.0), (16, 0.08), (31, 0.0),
    (46, 0.08), (61, 0.0), (76, 0.08),
    (91, 0.0), (106, 0.08), (120, 0.0)
]:
    root.location.z = height
    root.keyframe_insert(data_path="location", frame=frame)

# Head movement
animate_rotation(
    head_pivot, 0,
    [(1, 0), (30, -5), (60, 5), (90, -4), (120, 0)]
)

# Purple awakening orb
orb = sphere(
    "Awakening purple orb",
    (-1.65, -0.55, 2.8), 0.48, PURPLE
)

for frame, scale in [
    (1, 1.0), (30, 1.25), (60, 0.82),
    (90, 1.15), (120, 1.0)
]:
    orb.scale = (scale, scale, scale)
    orb.keyframe_insert(data_path="scale", frame=frame)

# Orbiting particles
for i in range(8):
    angle = math.tau * i / 8
    particle = sphere(
        "Void particle",
        (-1.65 + math.cos(angle) * 0.78,
         -0.55,
         2.8 + math.sin(angle) * 0.78),
        0.075, PURPLE_DARK
    )

    particle.keyframe_insert(data_path="location", frame=1)

    particle.location.x = -1.65 + math.cos(angle + 1.2) * 0.78
    particle.location.z = 2.8 + math.sin(angle + 1.2) * 0.78
    particle.keyframe_insert(data_path="location", frame=120)

# Camera
bpy.ops.object.camera_add(location=(7.8, -15.5, 7.2))
camera = bpy.context.object
camera.name = "Alex cinematic camera"

target = Vector((-0.15, 0.35, 2.35))
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 9.0
scene.camera = camera

# Render settings
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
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

# Render
os.makedirs(FRAMES_DIR, exist_ok=True)
scene.frame_set(1)

print("ALEX_ANIMATED_RENDER_STARTED")
bpy.ops.render.render(animation=True)

frames = [
    name for name in os.listdir(FRAMES_DIR)
    if name.startswith("frame_") and name.endswith(".png")
]

if len(frames) != FRAME_END:
    raise RuntimeError(
        "Expected %d frames, found %d" % (FRAME_END, len(frames))
    )

print("ALEX_FRAMES_CREATED:", len(frames))
        
