"""Separate, provisional folded-phone organizer; never overwrites production.

Blender 5.1: blender -b --factory-startup --python models/build_phone_organizer.py
Optional dimensions follow Blender's -- separator, e.g. -- --phone-length 124
--phone-height 88 --phone-depth 19. Coordinates and STL exports are millimeters.
The defaults are an ESTIMATED CASE ENVELOPE, not verified case measurements.
"""
from pathlib import Path
import argparse
import math
import sys

import bmesh
import bpy

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "models"))
import build_production as production

PHONE_REAR = 1.5
PHONE_BOTTOM = -44.0
SIDE_CLEARANCE = .6
DIVIDER_THICKNESS = 2.0
TAPER_LENGTH = 22.0
TOP_GAP = 10.0
BACK_THICKNESS = production.BACK_THICKNESS


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phone-length", type=float, default=124.0)
    parser.add_argument("--phone-height", type=float, default=88.0)
    parser.add_argument("--phone-depth", type=float, default=19.0)
    parser.add_argument("--confirmed-case", action="store_true",
                        help="Use only after these dimensions have been physically verified.")
    return parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])


def make_backing(divider_x):
    backing = production.extrude_xy("Phone variant shared backing",
        production.rounded_rectangle(-87, 87, -47, 47, 8), 0, BACK_THICKNESS)
    windows = [(-78, divider_x-4, -40, 41, 7),
               (divider_x+4, 79, -40, 41, 7)]
    for bounds in windows:
        if bounds[1]-bounds[0] <= 14:
            raise ValueError("Phone envelope leaves too little width for this two-window layout")
        cutter = production.extrude_xy("Leather opening cutter",
            production.rounded_rectangle(*bounds, steps=32), -1, 3)
        production.boolean(backing, cutter, "DIFFERENCE")
        bpy.data.objects.remove(cutter, do_unlink=True)
    return backing


def make_divider(x, end_y):
    start_y = end_y-TAPER_LENGTH
    outline = [(-48, 0), (end_y, 0)]
    for i in range(129):
        y = end_y-(end_y+48)*i/128
        t = max(0, min((y-start_y)/TAPER_LENGTH, 1))
        outline.append((y, BACK_THICKNESS+(20-BACK_THICKNESS)*math.cos(t*math.pi/2)**2))
    rings = [[(px, y, z) for y, z in outline]
             for px in (x-DIVIDER_THICKNESS/2, x+DIVIDER_THICKNESS/2)]
    faces = [rings[0], rings[1]]
    for i in range(len(outline)):
        j = (i+1) % len(outline)
        faces.append((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    obj = production.frame_v2.make_mesh("Higher straight phone divider", faces)
    bpy.context.view_layer.objects.active = obj
    bevel = obj.modifiers.new("Soft divider contact edges", "BEVEL")
    bevel.width = .35
    bevel.segments = 4
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    obj["taper_start_y_mm"] = start_y
    obj["taper_end_y_mm"] = end_y
    obj["top_gap_mm"] = TOP_GAP
    return obj


def build(args):
    if min(args.phone_length, args.phone_height, args.phone_depth) <= 0:
        raise ValueError("Phone dimensions must be positive")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = .001
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_cavity = True

    # Reuse the complete fitted production perimeter, with no rail edits.
    frame_parts = production.build_frame()
    perimeter = frame_parts[0]
    for unused in frame_parts[1:]:
        bpy.data.objects.remove(unused, do_unlink=True)
    frame_top = max((perimeter.matrix_world @ v.co).y for v in perimeter.data.vertices)
    end_y = frame_top-TOP_GAP
    # Straight inner side face at the phone's rear plane, from the fitted taper.
    inset = production.frame_v2.REAR_INSET*(1-PHONE_REAR/production.frame_v2.TAPER_END)
    inner_left = -79-(11-inset-production.frame_v2.RAIL_WIDTH)
    phone_left = inner_left+SIDE_CLEARANCE
    phone_right = phone_left+args.phone_length
    divider_x = phone_right+SIDE_CLEARANCE+DIVIDER_THICKNESS/2
    if PHONE_BOTTOM+args.phone_height > frame_top:
        raise ValueError("Estimated phone envelope extends above the fitted frame")
    backing = make_backing(divider_x)
    divider = make_divider(divider_x, end_y)
    mat = production.material("Charcoal phone organizer", (.105, .12, .13))
    groups = (("FRAME - editable sources", [perimeter, backing]),
              ("ORGANIZER - editable sources", [divider]))
    copies = []
    for name, parts in groups:
        collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)
        for source in parts:
            bm = bmesh.new()
            bm.from_mesh(source.data)
            bmesh.ops.triangulate(bm, faces=list(bm.faces))
            bm.to_mesh(source.data)
            bm.free()
            source.data.materials.append(mat)
            production.move_to(source, collection)
            duplicate = source.copy()
            duplicate.data = source.data.copy()
            scene.collection.objects.link(duplicate)
            copies.append(duplicate)
    result = copies[0]
    for other in copies[1:]:
        production.boolean(result, other)
        bpy.data.objects.remove(other, do_unlink=True)
    result.name = "PRINT - provisional phone organizer" if not args.confirmed_case else "PRINT - phone organizer"
    production.clean_mesh(result)
    volume = production.check_mesh(result)
    scene["case_envelope_status"] = "USER MEASURED" if args.confirmed_case else "PROVISIONAL ESTIMATE - CASE NOT VERIFIED"
    scene["case_envelope_mm"] = [args.phone_length, args.phone_height, args.phone_depth]
    scene["phone_bounds_min_mm"] = [phone_left, PHONE_BOTTOM, PHONE_REAR]
    scene["divider_center_x_mm"] = divider_x
    scene["frame_top_y_mm"] = frame_top
    scene["divider_taper_end_y_mm"] = end_y
    for collection in scene.collection.children:
        if "editable sources" in collection.name:
            collection.hide_render = True
            collection.hide_viewport = True
    bpy.ops.object.select_all(action="DESELECT")
    result.select_set(True)
    bpy.context.view_layer.objects.active = result
    stl_path = str(ROOT / "models/rimowa-phone-organizer.stl")
    bpy.ops.wm.stl_export(filepath=stl_path, export_selected_objects=True, apply_modifiers=True)
    bpy.ops.wm.stl_import(filepath=stl_path)
    imported = bpy.context.object
    assert math.isclose(production.check_mesh(imported), volume, rel_tol=1e-6)
    assert (imported.dimensions-result.dimensions).length < 1e-4
    bpy.data.objects.remove(imported, do_unlink=True)

    refs = bpy.data.collections.new("ITEMS - hidden provisional references")
    scene.collection.children.link(refs)
    phone = production.extrude_xy("Estimated folded phone with case - R6 proxy",
        production.rounded_rectangle(phone_left, phone_right, PHONE_BOTTOM,
                                     PHONE_BOTTOM+args.phone_height, 6, 32),
        PHONE_REAR, PHONE_REAR+args.phone_depth)
    phone.display_type = "WIRE"
    production.move_to(phone, refs)
    refs.hide_viewport = True
    refs.hide_render = True
    bpy.ops.object.select_all(action="DESELECT")
    result.select_set(True)
    bpy.context.view_layer.objects.active = result
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_distance = 240
                area.spaces.active.region_3d.view_location = (0, 0, 8)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "models/rimowa-phone-organizer.blend"))
    print("PHONE VARIANT VERIFIED MESH", tuple(round(d, 4) for d in result.dimensions),
          "volume mm3", round(volume, 2), "triangles", len(result.data.polygons))
    print(scene["case_envelope_status"], tuple(scene["case_envelope_mm"]))
    print("PHONE MIN", (phone_left, PHONE_BOTTOM, PHONE_REAR), "DIVIDER X", divider_x,
          "TAPER END Y", end_y, "FRAME TOP Y", frame_top, "TOP GAP", TOP_GAP)
    print("PHONE FRONT Z", PHONE_REAR+args.phone_depth,
          "RAIL DEPTH 20; purse closure and physical case fit remain unverified")


if __name__ == "__main__":
    build(options())
