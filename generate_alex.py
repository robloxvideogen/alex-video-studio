
import bpy
import math
import os
from mathutils import Vector

# Alex Video Studio - Blender 5 Workbench renderer
FRAME_END = 120
FPS = 24
FRAMES_DIR = "/tmp/alex_frames"

# Reset scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# Workbench visual settings
scene.display.shading.light = "STUDIO"
scene.display.shading.studio_light = "paint.sl"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "BOTH"

# Materials
def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    return mat

BLUE = material("Alex blue shirt", (0.04, 0.18, 0.85))
DARK = material("Dark trousers", (0.025, 0.035, 0.08))
SKIN = material("Alex skin", (0.78, 0.52, 0.34))
HAIR = material("Brown hair", (0.12, 0.055, 0.025))
BLACK = material("Eyes and shoes", (0.008, 0.008, 0.012))
GOLD = material("Academy gold", (0.85, 0.52, 0.08))
STONE = material("Academy stone", (0.24, 0.28, 0.36))
PURPLE = material("Void purple", (0.55, 0.02, 0.95))
PURPLE_DARK = material("Void particles", (0.25, 0.01, 0.55))

def cube(name, location, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Soft block edges", "BEVEL")
    bevel.width = 0.04
    bevel.segments = 2
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj

def sphere(name, location, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=8, radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

# Academy floor and background
cube("Academy floor", (0, 0, -0.18), (15, 13, 0.3), STONE)
cube("Academy back wall", (0, 4.0, 3.5), (15, 0.3, 7), STONE)

for x in [-5, -2.5, 2.5, 5]:
    cube("Academy pillar", (x, 3.65, 2.8), (0.5, 0.55, 5.6), GOLD)

cube("Academy upper trim", (0, 3.6, 5.5), (12, 0.5, 0.25), GOLD)

# Alex blocky character
cube("Alex torso", (0, 0, 2.0), (1.0, 0.55, 1.25), BLUE)
cube("Alex head", (0, -0.02, 3.05), (0.85, 0.7, 0.85), SKIN)
cube("Alex hair", (0, -0.02, 3.51), (0.9, 0.74, 0.22), HAIR)

# Face
cube("Left eye", (-0.19, -0.38, 3.12), (0.09, 0.045, 0.11), BLACK)
cube("Right eye", (0.19, -0.38, 3.12), (0.09, 0.045, 0.11), BLACK)

# Legs
cube("Alex left leg", (-0.25, 0, 1.15), (0.38, 0.45, 1.0), DARK)
cube("Alex right leg", (0.25, 0, 1.15), (0.38, 0.45, 1.0), DARK)

# Shoes
cube("Alex left shoe", (-0.25, -0.12, 0.55), (0.45, 0.65, 0.25), BLACK)
cube("Alex right shoe", (0.25, -0.12, 0.55), (0.45, 0.65, 0.25), BLACK)

# Left arm
cube("Alex left arm", (-0.68, 0, 2.0), (0.32, 0.42, 1.0), BLUE)

# Animated right arm
pivot = bpy.data.objects.new("Alex right shoulder pivot", None)
scene.collection.objects.link(pivot)
pivot.location = (0.5, 0, 2.5)

arm = cube("Alex right arm", (0.68, 0, 2.0), (0.32, 0.42, 1.0), BLUE)
arm.parent = pivot
arm.matrix_parent_inverse = pivot.matrix_world.inverted()

pivot.rotation_euler[1] = 0
pivot.keyframe_insert(data_path="rotation_euler", frame=1)

pivot.rotation_euler[1] = math.radians(-65)
pivot.keyframe_insert(data_path="rotation_euler", frame=72)
pivot.keyframe_insert(data_path="rotation_euler", frame=120)

# Purple Void orb
orb = sphere("Awakening purple orb", (-1.65, -0.55, 2.8), 0.48, PURPLE)

for frame, scale in [
    (1, 1.0),
    (30, 1.25),
    (60, 0.82),
    (90, 1.15),
    (120, 1.0)
]:
    orb.scale = (scale, scale, scale)
    orb.keyframe_insert(data_path="scale", frame=frame)

# Orbiting particles
for i in range(6):
    angle = math.tau * i / 6
    particle = sphere(
        "Void particle",
        (
            -1.65 + math.cos(angle) * 0.78,
            -0.55,
            2.8 + math.sin(angle) * 0.78
        ),
        0.09,
        PURPLE_DARK
    )

    particle.keyframe_insert(data_path="location", frame=1)

    particle.location.x = -1.65 + math.cos(angle + 1.0) * 0.78
    particle.location.z = 2.8 + math.sin(angle + 1.0) * 0.78
    particle.keyframe_insert(data_path="location", frame=120)

# Camera
bpy.ops.object.camera_add(location=(7.8, -15.5, 7.2))
camera = bpy.context.object
camera.name = "Alex scene camera"

target = Vector((-0.15, 0.35, 2.35))
direction = target - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 10.0
scene.camera = camera

# Render PNG frames instead of using Blender's removed FFMPEG image format
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x = 480
scene.render.resolution_y = 854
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

# Render animation
os.makedirs(FRAMES_DIR, exist_ok=True)
scene.frame_set(1)

print("ALEX_RENDER_STARTED")
bpy.ops.render.render(animation=True)

# Verify frame count
frames = [
    name for name in os.listdir(FRAMES_DIR)
    if name.startswith("frame_") and name.endswith(".png")
]

if len(frames) != FRAME_END:
    raise RuntimeError(
        "Expected %d PNG frames, found %d" % (FRAME_END, len(frames))
    )

print("ALEX_FRAMES_CREATED:", len(frames))
