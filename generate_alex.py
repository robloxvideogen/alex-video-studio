
import bpy
import math
import os
from mathutils import Vector

# ==========================================
# ALEX VIDEO STUDIO
# BLOCKY ROBLOX ANIMATION TEST
# Blender 5.0 compatible
# ==========================================

# OUTPUT
OUTPUT = "/tmp/alex_test.mp4"
os.makedirs("/tmp", exist_ok=True)

# CLEAR SCENE
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ==========================================
# MATERIALS
# ==========================================

def make_material(name, color, emission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = 0.65

    if emission:
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission

    return mat


blue = make_material("Alex Blue Shirt", (0.035, 0.18, 0.8))
skin = make_material("Alex Skin", (0.85, 0.55, 0.34))
black = make_material("Dark Pants", (0.035, 0.045, 0.09))
hair = make_material("Brown Hair", (0.12, 0.055, 0.025))
white = make_material("Eye White", (1, 1, 1))
purple = make_material("Purple Energy", (0.35, 0.02, 1), 5)
floor_mat = make_material("Academy Floor", (0.08, 0.10, 0.19))
stone = make_material("Academy Pillars", (0.19, 0.22, 0.34))


# ==========================================
# BLOCK CREATION
# ==========================================

def cube(name, location, dimensions, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    obj.data.materials.append(material)
    return obj


# ==========================================
# ACADEMY ENVIRONMENT
# ==========================================

cube(
    "Academy Floor",
    (0, 0, -0.15),
    (12, 12, 0.3),
    floor_mat
)

for x in [-3.5, 3.5]:
    cube(
        "Academy Pillar",
        (x, 1.4, 2),
        (0.8, 0.8, 4),
        stone
    )

# Background wall
cube(
    "Academy Back Wall",
    (0, 3, 2.5),
    (12, 0.3, 5),
    stone
)


# ==========================================
# ALEX CHARACTER
# ==========================================

head = cube(
    "Alex Square Head",
    (0, 0, 3.05),
    (1.05, 0.85, 1.05),
    skin
)

body = cube(
    "Alex Rectangular Torso",
    (0, 0, 2.0),
    (1.1, 0.55, 1.15),
    blue
)

left_arm = cube(
    "Alex Left Block Arm",
    (-0.82, 0, 2.05),
    (0.32, 0.38, 1.0),
    skin
)

right_arm = cube(
    "Alex Right Block Arm",
    (0.82, 0, 2.05),
    (0.32, 0.38, 1.0),
    skin
)

left_leg = cube(
    "Alex Left Block Leg",
    (-0.29, 0, 0.88),
    (0.42, 0.48, 1.05),
    black
)

right_leg = cube(
    "Alex Right Block Leg",
    (0.29, 0, 0.88),
    (0.42, 0.48, 1.05),
    black
)

# Hair
cube(
    "Alex Block Hair",
    (0, 0.04, 3.61),
    (1.12, 0.91, 0.22),
    hair
)

cube(
    "Alex Hair Fringe",
    (0, -0.43, 3.42),
    (0.75, 0.12, 0.25),
    hair
)

# Eyes
for x in [-0.23, 0.23]:
    cube(
        "Alex Eye",
        (x, -0.435, 3.12),
        (0.13, 0.055, 0.16),
        white
    )


# ==========================================
# PURPLE ENERGY ORB
# ==========================================

bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24,
    ring_count=12,
    radius=0.25,
    location=(1.15, -0.15, 2.5)
)

orb = bpy.context.object
orb.name = "Alex Purple Energy"
orb.data.materials.append(purple)

for frame, size in [
    (1, 0.35),
    (35, 1.0),
    (70, 0.55),
    (120, 1.15)
]:
    orb.scale = (size, size, size)
    orb.keyframe_insert(data_path="scale", frame=frame)


# ==========================================
# CHARACTER ANIMATION
# ==========================================

for frame, angle in [
    (1, 0),
    (35, -0.5),
    (70, -0.9),
    (120, -0.3)
]:
    right_arm.rotation_euler[1] = angle
    right_arm.keyframe_insert(
        data_path="rotation_euler",
        frame=frame
    )


# ==========================================
# CAMERA
# ==========================================

bpy.ops.object.camera_add(
    location=(0, -11, 4.0)
)

camera = bpy.context.object

target = Vector((0, 0, 1.85))
direction = target - camera.location

camera.rotation_euler = direction.to_track_quat(
    '-Z', 'Y'
).to_euler()

camera.data.type = 'ORTHO'
camera.data.ortho_scale = 7.0

bpy.context.scene.camera = camera


# ==========================================
# LIGHTING
# ==========================================

bpy.ops.object.light_add(
    type='AREA',
    location=(-4, -5, 7)
)

key_light = bpy.context.object
key_light.data.energy = 900
key_light.data.shape = 'DISK'
key_light.data.size = 6

bpy.ops.object.light_add(
    type='AREA',
    location=(4, 2, 5)
)

fill_light = bpy.context.object
fill_light.data.energy = 650
fill_light.data.size = 5


# ==========================================
# WORLD
# ==========================================

world = bpy.context.scene.world
world.color = (0.025, 0.025, 0.06)


# ==========================================
# RENDER SETTINGS
# ==========================================

scene = bpy.context.scene

scene.frame_start = 1
scene.frame_end = 120
scene.frame_set(1)

scene.render.fps = 24

scene.render.resolution_x = 480
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100

scene.render.engine = 'BLENDER_EEVEE'

# IMPORTANT: Blender 5.0 VIDEO EXPORT FIX
scene.render.image_settings.media_type = 'VIDEO'
scene.render.image_settings.file_format = 'FFMPEG'

scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'

scene.render.filepath = OUTPUT

scene.view_settings.view_transform = 'Standard'

scene.camera.data.lens = 50


# ==========================================
# RENDER ANIMATION
# ==========================================

print("================================")
print("ALEX VIDEO STUDIO")
print("STARTING RENDER")
print("================================")

bpy.ops.render.render(animation=True)

if not os.path.exists(OUTPUT):
    raise RuntimeError("VIDEO WAS NOT CREATED")

if os.path.getsize(OUTPUT) == 0:
    raise RuntimeError("VIDEO FILE IS EMPTY")

print("================================")
print("RENDER COMPLETE")
print("VIDEO:", OUTPUT)
print("SIZE:", os.path.getsize(OUTPUT), "bytes")
print("================================")
        
