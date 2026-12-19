# Orbit Shot - One-Click Model Showcase Generator
# Copyright (C) 2026 李盆儿. GPLv3 or later
# GitHub: https://github.com/iiangs/orbitshot
# Website: https://orbitshot.plugins.iiang.cn
# Contact: <help@iiang.cn>

# Blender registers properties through the annotation form `prop: bpy.props.XxxProperty(...)`,
# which Pylance reports as "Call expression not allowed in type expression".
# Disable only that diagnostic for this file.
# pyright: reportInvalidTypeForm=false

bl_info = {
    "name": "Orbit Shot",
    "author": "李盆儿",
    "version": (1, 1, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > OrbitShot",
    "description": "Generate rotating showcase video and cover image with one click",
    "category": "Render",
    "doc_url": "https://orbitshot.plugins.iiang.cn",
    "tracker_url": "https://github.com/iiangs/orbitshot/issues",
}

import bpy
import math
import os
from mathutils import Vector

# Cross-platform default output location: the user's Desktop
# expanduser("~") resolves to C:\Users\<name> on Windows, /Users/<name> on macOS
DEFAULT_OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop")

# Object types that count as "models" for the showcase
MODEL_TYPES = {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT', 'CURVES', 'VOLUME'}

ASPECT_RESOLUTIONS = {
    '9:16': (1080, 1920),
    '1:1': (1080, 1080),
    '16:9': (1920, 1080),
}

# name, light type, location, color (RGB), energy
LIGHT_PRESETS = {
    'STUDIO': [
        ("OS_KeyLight",  'SUN', (5, -5, 5),  (0.60, 0.60, 0.90), 2.0),
        ("OS_FillLight", 'SUN', (-5, -3, 2), (0.30, 0.30, 0.40), 0.8),
        ("OS_RimLight",  'SUN', (0, 8, 3),   (0.40, 0.40, 0.50), 1.2),
    ],
    'DRAMATIC': [
        ("OS_KeyLight",  'SUN', (6, -4, 8),  (0.90, 0.85, 0.70), 4.0),
        ("OS_FillLight", 'SUN', (-4, -2, 1), (0.10, 0.10, 0.15), 0.3),
        ("OS_RimLight",  'SUN', (0, 6, 2),   (0.50, 0.40, 0.30), 1.5),
    ],
    'SOFT': [
        ("OS_KeyLight",  'SUN', (3, -6, 4),  (0.80, 0.80, 0.85), 1.2),
        ("OS_FillLight", 'SUN', (-4, -4, 3), (0.70, 0.70, 0.75), 1.0),
        ("OS_RimLight",  'SUN', (0, 5, 5),   (0.60, 0.60, 0.65), 0.8),
    ],
}

OS_OBJECT_NAMES = (
    "OS_Background", "OS_OrbitCamera", "OS_CameraPivot",
    "OS_KeyLight", "OS_FillLight", "OS_RimLight",
)

# Simplified Chinese translations
TRANSLATION_ZH_HANS = {
    "OrbitShot": "旋转镜头",
    "Generate Video": "生成视频",
    "Open Output Folder": "打开输出目录",
    "Selection": "选择",
    "Model Selected": "已选中模型",
    "No Model Selected": "未选中模型",
    "Select a model in viewport": "请在视图中选中模型",
    "Size:": "尺寸：",
    "Output": "输出",
    "Render": "渲染",
    "Aspect Ratio": "画面比例",
    "Portrait 9:16": "竖屏 9:16",
    "Square 1:1": "方形 1:1",
    "Landscape 16:9": "横屏 16:9",
    "TikTok/Xiaohongshu portrait": "抖音/小红书竖屏",
    "Instagram square": "Instagram 方形",
    "YouTube landscape": "YouTube 横屏",
    "Output Directory": "输出目录",
    "Directory for exported videos and images": "导出视频和图片的目录",
    "Lighting": "光照",
    "Studio": "影棚",
    "Dramatic": "戏剧",
    "Soft": "柔和",
    "Soft studio three-point lighting": "柔和的影棚三点布光",
    "High contrast dramatic lighting": "高对比度戏剧性布光",
    "Gentle diffused lighting": "柔和的漫反射布光",
    "Background Color": "背景颜色",
    "Lens": "焦距",
    "Duration": "时长",
    "Rotations": "旋转圈数",
    "Number of full 360-degree turns in the video": "视频中模型旋转的整圈数",
}


def t(msg):
    """Translate message to Chinese if Blender is in Chinese"""
    try:
        if bpy.context and bpy.context.preferences.view.language == 'zh_HANS':
            return TRANSLATION_ZH_HANS.get(msg, msg)
    except:
        pass
    return msg


class OrbitShotPreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    output_dir: bpy.props.StringProperty(
        name="Output Directory",
        description="Directory for exported videos and images",
        default=DEFAULT_OUTPUT_DIR,
        subtype='DIR_PATH'
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "output_dir", text=t("Output Directory"))


class OrbitShotProperties(bpy.types.PropertyGroup):
    aspect_ratio: bpy.props.EnumProperty(
        name="Aspect Ratio",
        items=[
            ('9:16', "Portrait 9:16", "TikTok/Xiaohongshu portrait"),
            ('1:1', "Square 1:1", "Instagram square"),
            ('16:9', "Landscape 16:9", "YouTube landscape"),
        ],
        default='9:16'
    )

    light_preset: bpy.props.EnumProperty(
        name="Lighting",
        items=[
            ('STUDIO', "Studio", "Soft studio three-point lighting"),
            ('DRAMATIC', "Dramatic", "High contrast dramatic lighting"),
            ('SOFT', "Soft", "Gentle diffused lighting"),
        ],
        default='STUDIO'
    )

    bg_color: bpy.props.FloatVectorProperty(
        name="Background Color",
        subtype='COLOR',
        default=(0.15, 0.15, 0.18),
        min=0.0, max=1.0
    )

    camera_lens: bpy.props.IntProperty(
        name="Lens",
        default=85,
        min=24,
        max=200
    )

    video_duration: bpy.props.IntProperty(
        name="Duration",
        default=144,
        min=30,
        max=300
    )

    rotation_speed: bpy.props.FloatProperty(
        name="Rotations",
        description="Number of full 360-degree turns in the video",
        default=1.0,
        min=0.25,
        max=5.0
    )


def get_selected_bounds():
    """Get world-space bounding box of selected model objects"""
    selected = [o for o in bpy.context.selected_objects if o.type in MODEL_TYPES]
    if not selected:
        return None

    min_co = Vector((float('inf'),) * 3)
    max_co = Vector((float('-inf'),) * 3)

    for obj in selected:
        for corner in obj.bound_box:
            world_corner = obj.matrix_world @ Vector(corner)
            min_co.x = min(min_co.x, world_corner.x)
            min_co.y = min(min_co.y, world_corner.y)
            min_co.z = min(min_co.z, world_corner.z)
            max_co.x = max(max_co.x, world_corner.x)
            max_co.y = max(max_co.y, world_corner.y)
            max_co.z = max(max_co.z, world_corner.z)

    center = (min_co + max_co) / 2
    size = max_co - min_co
    return center, size, min_co, max_co


def cleanup_orbitshot_data():
    """Remove any leftover objects/worlds from previous or failed runs"""
    for name in OS_OBJECT_NAMES:
        obj = bpy.data.objects.get(name)
        if obj:
            bpy.data.objects.remove(obj, do_unlink=True)
    for world in list(bpy.data.worlds):
        if world.name.startswith("OS_World"):
            bpy.data.worlds.remove(world)


def store_scene_state():
    scene = bpy.context.scene
    render = scene.render
    img = render.image_settings
    return {
        'res_x': render.resolution_x,
        'res_y': render.resolution_y,
        'res_pct': render.resolution_percentage,
        'film_transparent': render.film_transparent,
        'frame_start': scene.frame_start,
        'frame_end': scene.frame_end,
        'frame_current': scene.frame_current,
        'camera': scene.camera,
        'world': scene.world,
        'media_type': getattr(img, 'media_type', None),
        'file_format': img.file_format,
        'ffmpeg_format': render.ffmpeg.format,
        'ffmpeg_codec': render.ffmpeg.codec,
        'crf': render.ffmpeg.constant_rate_factor,
        'filepath': render.filepath,
    }


def restore_scene(stored):
    """Restore original scene state"""
    scene = bpy.context.scene
    render = scene.render
    img = render.image_settings

    cleanup_orbitshot_data()

    # Ensure default output dir exists if it was set but doesn't exist yet
    if not os.path.exists(DEFAULT_OUTPUT_DIR):
        os.makedirs(DEFAULT_OUTPUT_DIR, exist_ok=True)

    scene.world = stored['world']
    scene.camera = stored['camera']
    render.resolution_x = stored['res_x']
    render.resolution_y = stored['res_y']
    render.resolution_percentage = stored['res_pct']
    render.film_transparent = stored['film_transparent']
    scene.frame_start = stored['frame_start']
    scene.frame_end = stored['frame_end']
    scene.frame_set(stored['frame_current'])

    # Restore media_type BEFORE file_format (Blender 5.0+ requirement)
    if stored.get('media_type'):
        img.media_type = stored['media_type']
    img.file_format = stored['file_format']
    render.ffmpeg.format = stored['ffmpeg_format']
    render.ffmpeg.codec = stored['ffmpeg_codec']
    render.ffmpeg.constant_rate_factor = stored['crf']
    render.filepath = stored['filepath']


def setup_scene(aspect_ratio='9:16'):
    """Setup scene render settings"""
    scene = bpy.context.scene
    res_x, res_y = ASPECT_RESOLUTIONS[aspect_ratio]
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False


def create_world_background(color=(0.15, 0.15, 0.18)):
    """Solid world background, visible from every camera angle during the orbit"""
    world = bpy.data.worlds.new("OS_World")
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    # Clear existing nodes and create fresh setup
    nodes.clear()
    bg = nodes.new(type='ShaderNodeBackground')
    bg.location = (0, 0)
    output = nodes.new(type='ShaderNodeOutputWorld')
    output.location = (200, 0)
    links.new(bg.outputs['Background'], output.inputs['Surface'])

    bg.inputs['Color'].default_value = (*color, 1.0)
    bg.inputs['Strength'].default_value = 1.0

    bpy.context.scene.world = world
    return world


def create_lights(preset='STUDIO', target=(0, 0, 0)):
    """Create three-point lighting setup, aimed at the model"""
    lights = []
    light_configs = LIGHT_PRESETS.get(preset, LIGHT_PRESETS['STUDIO'])
    target = Vector(target)

    for name, light_type, location, color, energy in light_configs:
        bpy.ops.object.light_add(type=light_type, location=location)
        light = bpy.context.active_object
        light.name = name
        light.data.energy = energy
        light.data.color = color  # RGB, 3 components

        # SUN lights shine along their local -Z axis; aim them at the model
        direction = target - light.location
        light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        lights.append(light)

    return lights


def get_fit_distance(max_dim, aspect_ratio, lens):
    """Distance needed so the model fits the frame in both dimensions"""
    sensor = 36.0  # Blender default sensor width in mm
    res_x, res_y = ASPECT_RESOLUTIONS[aspect_ratio]

    # With sensor fit AUTO, the 36mm sensor maps to the larger image dimension
    if res_x >= res_y:
        half_w = sensor / 2.0
        half_h = half_w * res_y / res_x
    else:
        half_h = sensor / 2.0
        half_w = half_h * res_x / res_y

    dist_w = max_dim * lens / (2.0 * half_w)
    dist_h = max_dim * lens / (2.0 * half_h)
    return max(dist_w, dist_h) * 1.25  # 25% breathing room


def create_orbit_camera(target_center, max_dim, lens=85, aspect_ratio='9:16'):
    """Create orbit camera rig (pivot empty + camera)"""
    distance = get_fit_distance(max_dim, aspect_ratio, lens)

    bpy.ops.object.empty_add(type='PLAIN_AXES', location=target_center)
    pivot = bpy.context.active_object
    pivot.name = "OS_CameraPivot"

    bpy.ops.object.camera_add(location=(0, 0, 0))
    cam_obj = bpy.context.active_object
    cam_obj.name = "OS_OrbitCamera"
    cam_obj.data.type = 'PERSP'
    cam_obj.data.lens = lens
    cam_obj.data.clip_end = max(1000.0, distance * 10.0)

    track = cam_obj.constraints.new(type='TRACK_TO')
    track.target = pivot
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'

    cam_obj.parent = pivot
    cam_obj.location = (0, -distance, 0)
    cam_obj.rotation_euler = (0, 0, 0)

    return cam_obj, pivot


def setup_animation(pivot, duration_frames, rotation_speed):
    """Setup linear 360-degree rotation animation"""
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = duration_frames

    pivot.animation_data_clear()

    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert(data_path="rotation_euler", index=2, frame=1)

    total_rotation = 2 * math.pi * rotation_speed
    pivot.rotation_euler = (0, 0, total_rotation)
    pivot.keyframe_insert(data_path="rotation_euler", index=2, frame=duration_frames)

    # Linear interpolation = constant rotation speed
    try:
        for fcurve in pivot.animation_data.action.fcurves:
            for keyframe in fcurve.keyframe_points:
                keyframe.interpolation = 'LINEAR'
    except Exception:
        pass


class OT_OrbitShotOpenOutput(bpy.types.Operator):
    """Open the output folder in the system file browser"""
    bl_idname = "orbit_shot.open_output"
    bl_label = "Open Output Folder"
    bl_translation_context = __name__

    def execute(self, context):
        prefs = context.preferences.addons[__name__].preferences
        path = prefs.output_dir
        if not os.path.exists(path):
            path = DEFAULT_OUTPUT_DIR
        try:
            os.makedirs(path, exist_ok=True)
            path = bpy.path.abspath(path)
            bpy.ops.wm.path_open(filepath=path)
        except Exception as exc:
            self.report({'ERROR'}, f"Cannot open folder: {exc}")
            return {'CANCELLED'}
        return {'FINISHED'}


class OT_OrbitShotGenerate(bpy.types.Operator):
    """Generate rotating showcase video and cover image"""
    bl_idname = "orbit_shot.generate"
    bl_label = "Generate Video"
    bl_options = {'REGISTER'}
    bl_translation_context = __name__

    def execute(self, context):
        props = context.scene.orbit_shot_props
        prefs = context.preferences.addons[__name__].preferences

        bounds_data = get_selected_bounds()
        if not bounds_data:
            self.report({'ERROR'}, "Please select a model first")
            return {'CANCELLED'}

        center, size, min_co, max_co = bounds_data
        max_dim = max(size.x, size.y, size.z)
        if max_dim <= 0:
            self.report({'ERROR'}, "Selected model has no size")
            return {'CANCELLED'}

        output_dir = prefs.output_dir
        if not os.path.exists(output_dir):
            output_dir = DEFAULT_OUTPUT_DIR
            os.makedirs(output_dir, exist_ok=True)
        
        output_dir = bpy.path.abspath(output_dir)

        base_name = "orbit_shot"
        scene = context.scene
        stored_data = store_scene_state()

        try:
            cleanup_orbitshot_data()
            setup_scene(props.aspect_ratio)
            create_world_background(tuple(props.bg_color))
            create_lights(props.light_preset, center)
            cam_obj, pivot = create_orbit_camera(center, max_dim, props.camera_lens, props.aspect_ratio)
            setup_animation(pivot, props.video_duration, props.rotation_speed)

            scene.camera = cam_obj

            # Render cover image
            scene.frame_set(1)
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = os.path.join(output_dir, f"{base_name}_cover.png")
            bpy.ops.render.render(write_still=True)

            # Render video
            img = scene.render.image_settings
            if hasattr(img, 'media_type'):
                img.media_type = 'VIDEO'
            img.file_format = 'FFMPEG'
            scene.render.ffmpeg.format = 'MPEG4'
            scene.render.ffmpeg.codec = 'H264'
            scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
            scene.render.ffmpeg.audio_codec = 'NONE'
            scene.render.filepath = os.path.join(output_dir, f"{base_name}.mp4")
            bpy.ops.render.render(animation=True)
        finally:
            restore_scene(stored_data)

        self.report({'INFO'}, f"Complete! Output: {output_dir}")
        return {'FINISHED'}


class PT_OrbitShotPanel(bpy.types.Panel):
    """OrbitShot main panel"""
    bl_label = "OrbitShot"
    bl_idname = "VIEW3D_PT_orbit_shot"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'OrbitShot'

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        props = context.scene.orbit_shot_props
        prefs = context.preferences.addons[__name__].preferences

        # Selection status box
        selected = [o for o in context.selected_objects if o.type in MODEL_TYPES]
        box = layout.box()
        box.label(text=t("Selection"), icon='OBJECT_DATA')
        if selected:
            box.label(text=t("Model Selected"), icon='CHECKMARK')
            bounds = get_selected_bounds()
            if bounds:
                _, size, _, _ = bounds
                box.label(text=t("Size:") + f" {size.x:.2f} x {size.y:.2f} x {size.z:.2f}")
        else:
            box.label(text=t("No Model Selected"), icon='ERROR')
            box.label(text=t("Select a model in viewport"))

        layout.separator()

        # Output settings box
        box = layout.box()
        box.label(text=t("Output"), icon='OUTPUT')
        box.prop(props, "aspect_ratio", text=t("Aspect Ratio"))
        box.prop(prefs, "output_dir", text=t("Output Directory"))

        layout.separator()

        # Render settings box
        box = layout.box()
        box.label(text=t("Render"), icon='RENDER_STILL')
        box.prop(props, "light_preset", text=t("Lighting"))
        box.prop(props, "bg_color", text=t("Background Color"))
        box.prop(props, "camera_lens", text=t("Lens"))
        box.prop(props, "video_duration", text=t("Duration"))
        box.prop(props, "rotation_speed", text=t("Rotations"))

        layout.separator()

        # Buttons
        row = layout.row()
        row.scale_y = 2.0
        row.operator("orbit_shot.generate", text=t("Generate Video"), icon='PLAY')
        row = layout.row()
        row.scale_y = 2.0
        row.operator("orbit_shot.open_output", text=t("Open Output Folder"), icon='FILE_FOLDER')



classes = (
    OrbitShotPreferences,
    OrbitShotProperties,
    OT_OrbitShotGenerate,
    OT_OrbitShotOpenOutput,
    PT_OrbitShotPanel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.orbit_shot_props = bpy.props.PointerProperty(type=OrbitShotProperties)
    bpy.app.translations.register(__name__, {'zh_HANS': TRANSLATION_ZH_HANS})


def unregister():
    bpy.app.translations.unregister(__name__)
    del bpy.types.Scene.orbit_shot_props
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)