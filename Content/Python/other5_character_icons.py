"""Character icon capture for the Other5Characters plugin.

Opens (or first builds) the level /Other5Characters/IconCapture/L_CharacterIconCapture: a backdrop, neutral studio
lights and a camera, with no sky, fog or weather. Every character mesh in the plugin is stood in front of the camera
in turn and photographed over real editor frames, and the picture is saved as /Other5Characters/Icons/T_Icon_<Mesh>.
Re-running replaces the pictures in place, so anything that uses them keeps its references.

Run from the editor's Python console (Output Log > Python, or the Cmd box with `py`):

    import other5_character_icons as icons
    icons.capture()            # builds the level the first time, then photographs every character
    icons.capture(['SKM_Quinn'])   # only these meshes
    icons.build_level(force=True)  # rebuild the level from scratch (loses hand tweaks to its lights)

Tweak the look by moving the level's lights or editing its post process volume, then capture again.
"""

import unreal

PLUGIN = '/Other5Characters'
FOLDER = PLUGIN + '/IconCapture'
LEVEL = FOLDER + '/L_CharacterIconCapture'
TARGET = FOLDER + '/RT_CharacterIcon'
BACKDROP = FOLDER + '/MI_IconBackdrop'
ICONS = PLUGIN + '/Icons'
SIZE = 512

# Folders and meshes that aren't characters to pick (Epic's template, the stand-in, the shared skeleton mesh).
SKIP_FOLDERS = ('/Template/', '/Other5StandIn/')
SKIP_NAMES = {'SK_Mannequin'}

CAMERA_LABEL = 'IconCamera'
FOV = 30.0
DISTANCE = 95.0      # cm from the face
LOOK_DOWN = 8.0      # cm the camera sits above the head bone
WAIT_TICKS = 40      # frames for meshes and textures to stream in before each photo


def _assets():
    return unreal.EditorAssetLibrary


def _log(text):
    unreal.log('Character icons: ' + text)


def characters():
    """Package paths of every character skeletal mesh in the plugin."""
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    found = registry.get_assets(unreal.ARFilter(
        class_paths=[unreal.TopLevelAssetPath('/Script/Engine', 'SkeletalMesh')],
        package_paths=[PLUGIN], recursive_paths=True))
    out = []
    for data in found:
        path = str(data.package_name)
        if any(skip in path for skip in SKIP_FOLDERS) or str(data.asset_name) in SKIP_NAMES:
            continue
        out.append(path)
    return sorted(out)


def _make_target():
    if _assets().does_asset_exist(TARGET):
        return unreal.load_asset(TARGET)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    target = tools.create_asset('RT_CharacterIcon', FOLDER, unreal.TextureRenderTarget2D, unreal.TextureRenderTargetFactoryNew())
    target.set_editor_property('size_x', SIZE)
    target.set_editor_property('size_y', SIZE)
    target.set_editor_property('render_target_format', unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    target.set_editor_property('clear_color', unreal.LinearColor(0.05, 0.06, 0.08, 1.0))
    _assets().save_loaded_asset(target)
    return target


def _make_backdrop():
    if _assets().does_asset_exist(BACKDROP):
        return unreal.load_asset(BACKDROP)
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset('MI_IconBackdrop', FOLDER, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    material.set_editor_property('parent', unreal.load_asset('/Engine/BasicShapes/BasicShapeMaterial'))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(material, 'Color', unreal.LinearColor(0.12, 0.13, 0.16, 1.0))
    _assets().save_loaded_asset(material)
    return material


def _light(actors, cls, label, location, look_at, intensity):
    light = actors.spawn_actor_from_class(cls, location)
    light.set_actor_label(label)
    light.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(location, look_at), False)
    component = light.get_component_by_class(unreal.LocalLightComponent)
    component.set_editor_property('intensity_units', unreal.LightUnits.UNITLESS)
    component.set_editor_property('intensity', intensity)
    component.set_editor_property('attenuation_radius', 1000.0)
    component.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    return light


def build_level(force=False):
    """Opens the capture level, building it (and its render target and backdrop material) if it doesn't exist."""
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if _assets().does_asset_exist(LEVEL) and not force:
        levels.load_level(LEVEL)
        return
    target = _make_target()
    backdrop_material = _make_backdrop()
    if _assets().does_asset_exist(LEVEL):
        _assets().delete_asset(LEVEL)
    levels.new_level(LEVEL)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    head = unreal.Vector(0.0, 0.0, 160.0)

    # A flat backdrop behind the character, facing the camera (+X). The engine plane faces +Z.
    backdrop = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(-120.0, 0.0, 150.0))
    backdrop.set_actor_label('Backdrop')
    backdrop.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False)
    backdrop.set_actor_scale3d(unreal.Vector(6.0, 6.0, 1.0))
    mesh = backdrop.static_mesh_component
    mesh.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Plane'))
    mesh.set_material(0, backdrop_material)
    mesh.set_editor_property('cast_shadow', False)

    # Key from the front-left and above, a softer fill from the right, a rim from behind to lift the head off the backdrop.
    _light(actors, unreal.PointLight, 'KeyLight', unreal.Vector(150.0, -110.0, 240.0), head, 8000.0)
    _light(actors, unreal.PointLight, 'FillLight', unreal.Vector(150.0, 140.0, 160.0), head, 3000.0)
    _light(actors, unreal.PointLight, 'RimLight', unreal.Vector(-130.0, 70.0, 280.0), head, 6000.0)

    # Fixed exposure and no grading, so every icon comes out the same however the project's levels are set up.
    volume = actors.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0.0, 0.0, 0.0))
    volume.set_actor_label('IconLook')
    volume.set_editor_property('unbound', True)
    settings = volume.settings
    settings.set_editor_property('override_auto_exposure_method', True)
    settings.set_editor_property('auto_exposure_method', unreal.AutoExposureMethod.AEM_MANUAL)
    settings.set_editor_property('override_auto_exposure_apply_physical_camera_exposure', True)
    settings.set_editor_property('auto_exposure_apply_physical_camera_exposure', False)
    settings.set_editor_property('override_auto_exposure_bias', True)
    settings.set_editor_property('auto_exposure_bias', 0.0)
    settings.set_editor_property('override_vignette_intensity', True)
    settings.set_editor_property('vignette_intensity', 0.0)
    settings.set_editor_property('override_bloom_intensity', True)
    settings.set_editor_property('bloom_intensity', 0.0)
    volume.set_editor_property('settings', settings)

    camera = actors.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(DISTANCE, 0.0, 168.0))
    camera.set_actor_label(CAMERA_LABEL)
    camera.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=180.0), False)
    capture = camera.capture_component2d
    capture.set_editor_property('texture_target', target)
    capture.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    capture.set_editor_property('capture_every_frame', False)
    capture.set_editor_property('capture_on_movement', False)
    capture.set_editor_property('fov_angle', FOV)

    levels.save_current_level()
    _log('built ' + LEVEL)


def _find_camera():
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label() == CAMERA_LABEL and isinstance(actor, unreal.SceneCapture2D):
            return actor
    return None


def _save_icon(target, mesh_name):
    """Turns the render target into T_Icon_<mesh> in ICONS, replacing an existing one in place."""
    final = ICONS + '/T_Icon_' + mesh_name
    made = unreal.RenderingLibrary.render_target_create_static_texture2d_editor_only(
        target, 'T_IconNew_' + mesh_name, unreal.TextureCompressionSettings.TC_DEFAULT, unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    if made is None:
        unreal.log_error('Character icons: could not make a texture for ' + mesh_name)
        return None
    made.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    made.set_editor_property('never_stream', True)
    made.set_editor_property('compression_no_alpha', True)
    if _assets().does_asset_exist(final):
        old = unreal.load_asset(final)
        _assets().consolidate_assets(made, [old])
    _assets().rename_loaded_asset(made, final)
    _assets().save_asset(final, only_if_is_dirty=False)
    return final


class _Capture(object):
    def __init__(self, meshes, on_done):
        self.meshes = list(meshes)
        self.on_done = on_done
        self.camera = _find_camera()
        self.target = unreal.load_asset(TARGET)
        self.body = None
        self.mesh_name = None
        self.wait = 0
        self.saved = []
        self.busy = False
        self.done = False
        self.handle = unreal.register_slate_post_tick_callback(self.tick)

    def finish(self):
        if self.done:
            return
        self.done = True
        unreal.unregister_slate_post_tick_callback(self.handle)
        _log('saved %d icon(s): %s' % (len(self.saved), ', '.join(self.saved)))
        if self.on_done is not None:
            self.on_done(self.saved)

    def tick(self, delta):
        # Saving a package ticks Slate again: don't step while a step is still running.
        if self.busy or self.done:
            return
        self.busy = True
        try:
            self.step()
        except Exception as error:
            unreal.log_error('Character icons: ' + str(error))
            self.finish()
        finally:
            self.busy = False

    def step(self):
        actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        if self.body is None:
            if not self.meshes:
                self.finish()
                return
            path = self.meshes.pop(0)
            mesh = unreal.load_asset(path)
            self.mesh_name = mesh.get_name()
            # Characters face +Y in their assets, as Epic's mannequins do: turn them to face the camera (+X).
            self.body = actors.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=-90.0))
            component = self.body.skeletal_mesh_component
            component.set_skinned_asset_and_update(mesh)
            component.set_forced_lod(1)
            self.wait = WAIT_TICKS
            return
        self.wait -= 1
        component = self.body.skeletal_mesh_component
        if self.wait == WAIT_TICKS // 2:
            if not component.does_socket_exist('head'):
                _log('skipped %s (no head bone)' % self.mesh_name)
                self.drop(actors)
                return
            head = component.get_socket_location('head')
            self.camera.set_actor_location(unreal.Vector(head.x + DISTANCE, head.y, head.z + LOOK_DOWN), False, False)
            self.camera.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=180.0), False)
        if self.wait == 1:
            self.camera.capture_component2d.capture_scene()
        if self.wait <= 0:
            saved = _save_icon(self.target, self.mesh_name)
            if saved is not None:
                self.saved.append(saved)
            self.drop(actors)

    def drop(self, actors):
        actors.destroy_actor(self.body)
        self.body = None


_running = []


def capture(only=None, on_done=None):
    """Photographs every character in the plugin (or only the mesh names given) into /Other5Characters/Icons."""
    build_level()
    if _find_camera() is None:
        unreal.log_error('Character icons: no %s SceneCapture2D in %s; run build_level(force=True)' % (CAMERA_LABEL, LEVEL))
        return
    meshes = characters()
    if only:
        meshes = [m for m in meshes if m.rsplit('/', 1)[-1] in set(only)]
    _log('capturing ' + ', '.join(m.rsplit('/', 1)[-1] for m in meshes))
    _running[:] = [_Capture(meshes, on_done)]
