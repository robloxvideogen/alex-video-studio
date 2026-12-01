
import bpy
import math
import os
from mathutils import Vector

OUTPUT = "/tmp/alex_test.mp4"
FPS = 24
FRAME_END = 120

# Clear the scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"

# Workbench rendering settings
shading = scene.display.shading
shading.light = "STUDIO"
shading.studio_light = "paint.sl"
shading.color_type = "MATERIAL"
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = "BOTH"
shading.curvature_ridge_factor = 1.25
shading.curvature_valley_factor = 1.0
shading.background_type = "WORLD"
shading.show_specular_highlight = True
scene.world.color = (0.018, 0.012, 0.035)

# Materials
def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    return m

BLUE = mat("Alex blue shirt", (0.035, 0.22, 0.85))
DARK_BLUE = mat("Shirt details", (0.015, 0.07, 0.30))
PANTS = mat("Dark trousers", (0.035, 0.045, 0.10))
SKIN = mat("Skin", (0.72, 0.43, 0.25))
HAIR = mat("Brown hair", (0.12, 0.045, 0.018))
WHITE = mat("Eyes white", (0.95, 0.95, 1.0))
BLACK = mat("Black", (0.008, 0.008, 0.012))
PURPLE = mat("Void purple", (0.48, 0.025, 0.95))
PURPLE_DARK = mat("Dark purple", (0.12, 0.008, 0.30))
FLOOR = mat("Academy floor", (0.12, 0.13, 0.19))
WALL = mat("Academy wall", (0.055, 0.045, 0.10))
STONE = mat("Pillars", (0.25, 0.24, 0.34))
GOLD = mat("Gold trim", (0.75, 0.48, 0.12))

# Geometry helpers
def cube(name, location, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(material)
    return obj

def sphere(name, location, radius, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=16, ring_count=8, radius=radius, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

# Academy environment
cube("Academy floor", (0, 0, -0.18), (18, 16, 0.35), FLOOR)
cube("Academy back wall", (0, 3.8, 4), (18, 0.35, 8), WALL)

for x in (-6, -3, 3, 6):
    cube("Academy pillar", (x, 2.8, 3), (0.75, 0.75, 6), STONE)
    cube("Pillar gold cap", (x, 2.8, 6.1), (0.95, 0.9, 0.22), GOLD)

cube("Wall upper trim", (0, 3.55, 6.8), (14, 0.18, 0.18), GOLD)

# Alex's legs and shoes
cube("Alex left leg", (0.28, 0, 0.72), (0.42, 0.48, 1.35), PANTS)
cube("Alex right leg", (-0.28, 0, 0.72), (0.42, 0.48, 1.35), PANTS)
cube("Alex left shoe", (0.28, -0.16, 0.12), (0.48, 0.72, 0.24), BLACK)
cube("Alex right shoe", (-0.28, -0.16, 0.12), (0.48, 0.72, 0.24), BLACK)

# Alex's body
cube("Alex blue torso", (0, 0, 2.05), (1.05, 0.58, 1.35), BLUE)
cube("Alex shirt stripe", (0, -0.301, 2.05), (0.12, 0.025, 1.0), DARK_BLUE)
cube("Alex neck", (0, 0, 2.83), (0.32, 0.34, 0.32), SKIN)

# Alex's head and hair
cube("Alex head", (0, -0.015, 3.38), (0.92, 0.78, 0.92), SKIN)
cube("Alex hair top", (0, 0.005, 3.88), (0.98, 0.82, 0.24), HAIR)
cube("Alex hair left", (-0.40, 0.005, 3.68), (0.18, 0.80, 0.42), HAIR)
cube("Alex hair right", (0.40, 0.005, 3.68), (0.18, 0.80, 0.42), HAIR)

# Eyes and eyebrows
for x in (-0.20, 0.20):
    cube("Alex eye", (x, -0.414, 3.43), (0.16, 0.045, 0.19), WHITE)
    cube("Alex pupil", (x, -0.444, 3.42), (0.075, 0.025, 0.11), BLACK)
    cube("Alex eyebrow", (x, -0.435, 3.59), (0.19, 0.035, 0.055), HAIR)

# Left arm
cube("Alex left arm", (-0.70, 0, 2.18), (0.34, 0.42, 1.05), SKIN)

# Right arm with shoulder pivot
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0.70, 0, 2.68))
pivot = bpy.context.object
pivot.name = "Alex right shoulder pivot"

arm = cube("Alex right arm", (0.70, 0, 2.18), (0.34, 0.42, 1.05), SKIN)
arm.parent = pivot
arm.matrix_parent_inverse = pivot.matrix_world.inverted()

pivot.rotation_mode = "XYZ"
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

# Orbiting purple particles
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

# Video settings
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x = 480
scene.render.resolution_y = 854
scene.render.resolution_percentage = 100

scene.render.image_settings.file_format = "FFMPEG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.media_type = "VIDEO"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = OUTPUT
scene.render.use_file_extension = True

scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

# Render
scene.frame_set(1)
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

bpy.ops.render.render(animation=True)

if not os.path.exists(OUTPUT) or os.path.getsize(OUTPUT) == 0:
    raise RuntimeError("Render failed: MP4 was not created.")

print("ALEX_VIDEO_CREATED:", OUTPUT)
print("ALEX_VIDEO_BYTES:", os.path.getsize(OUTPUT))
