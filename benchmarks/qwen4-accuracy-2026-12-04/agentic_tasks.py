"""Agentic engineering tasks: the model works through mock FreeCAD and KiCad MCP servers (OpenAI-style tools), over
several turns, and is graded on the final state of the model or board, not on its wording.

Each task gives the server ("freecad" or "kicad"), the user request, a setup function and a check(env, final_text)
that returns (passed, note). The mocks are deterministic and return errors the way a real server would (unknown
object, radius too large, reference already used), so recovering from an error is part of the test.
"""
import copy
import json
import math
import re

# ================================================================ FreeCAD mock

def _tool(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": required}}}


NUM = {"type": "number"}
STR = {"type": "string"}

FREECAD_TOOLS = [
    _tool("fc_get_document_info", "Name, folder on disk and units of the open FreeCAD document.", {}, []),
    _tool("fc_list_objects", "List the document's objects with their type and whether they are visible (inputs of a "
          "boolean or fillet are hidden).", {}, []),
    _tool("fc_get_properties", "Dimensions, placement and bounding box of one object.", {"name": STR}, ["name"]),
    _tool("fc_create_primitive", "Create a Part primitive. box: length (X), width (Y), height (Z); its position is "
          "its minimum corner. cylinder: radius, height, axis along Z; its position is the centre of its bottom face. "
          "sphere: radius; position is its centre.",
          {"kind": {"type": "string", "enum": ["box", "cylinder", "sphere"]}, "name": STR, "length": NUM, "width": NUM,
           "height": NUM, "radius": NUM, "x": NUM, "y": NUM, "z": NUM}, ["kind", "name"]),
    _tool("fc_boolean", "Boolean operation creating a new object; base and tool become hidden inputs of it.",
          {"operation": {"type": "string", "enum": ["cut", "fuse", "common"]}, "base": STR, "tool": STR, "name": STR},
          ["operation", "base", "tool", "name"]),
    _tool("fc_fillet", "Round all edges of an object with the given radius, creating a new object.",
          {"object": STR, "radius": NUM, "name": STR}, ["object", "radius", "name"]),
    _tool("fc_set_property", "Change a primitive's Length, Width, Height, Radius, or its position X, Y, Z.",
          {"name": STR, "property": {"type": "string", "enum": ["Length", "Width", "Height", "Radius", "X", "Y", "Z"]},
           "value": NUM}, ["name", "property", "value"]),
    _tool("fc_delete", "Delete an object. Refused if another object uses it.", {"name": STR}, ["name"]),
    _tool("fc_export", "Export objects to a STEP (.step/.stp) or STL (.stl) file. The path must be absolute.",
          {"objects": {"type": "array", "items": STR}, "path": STR}, ["objects", "path"]),
]

PRIM_PARAMS = {"box": ("length", "width", "height"), "cylinder": ("radius", "height"), "sphere": ("radius",)}


class FreeCAD:
    tools = FREECAD_TOOLS
    system = ("You are an engineering assistant connected to FreeCAD through MCP tools. Units are millimetres. Use the "
              "tools to do what the user asks, check your work, and finish with a short summary of what you did.")

    def __init__(self, folder="C:/work/enclosure/"):
        self.folder, self.objects, self.exports, self.log = folder, {}, [], []

    # -- model helpers
    def add(self, kind, name, pos=(0, 0, 0), **params):
        self.objects[name] = {"kind": kind, "params": params, "pos": list(pos), "inputs": []}

    def users(self, name):
        return [n for n, o in self.objects.items() if name in o["inputs"]]

    def bbox(self, name):
        o = self.objects[name]
        p, k, x, y, z = o["params"], o["kind"], *o["pos"]
        if k == "box":
            return [x, y, z, x + p["length"], y + p["width"], z + p["height"]]
        if k == "cylinder":
            return [x - p["radius"], y - p["radius"], z, x + p["radius"], y + p["radius"], z + p["height"]]
        if k == "sphere":
            r = p["radius"]
            return [x - r, y - r, z - r, x + r, y + r, z + r]
        a = self.bbox(o["inputs"][0])
        if k == "fuse":
            b = self.bbox(o["inputs"][1])
            return [min(a[i], b[i]) for i in range(3)] + [max(a[i], b[i]) for i in range(3, 6)]
        if k == "common":
            b = self.bbox(o["inputs"][1])
            return [max(a[i], b[i]) for i in range(3)] + [min(a[i], b[i]) for i in range(3, 6)]
        return a   # cut, fillet

    def flatten(self, name):
        """Primitives added and removed by an object's history: (positives, negatives)."""
        o = self.objects[name]
        if o["kind"] in PRIM_PARAMS:
            return [name], []
        if o["kind"] == "fillet":
            return self.flatten(o["inputs"][0])
        a = self.flatten(o["inputs"][0])
        b = self.flatten(o["inputs"][1])
        if o["kind"] == "cut":
            return a[0], a[1] + b[0]
        return a[0] + b[0], a[1] + b[1]

    # -- tools
    def call(self, name, args):
        self.log.append((name, args))
        fn = getattr(self, name, None)
        if fn is None or not name.startswith("fc_"):
            return {"error": f"unknown tool {name}"}
        try:
            return fn(**args)
        except TypeError as e:
            return {"error": f"bad arguments: {e}"}

    def fc_get_document_info(self):
        return {"document": "Enclosure", "folder": self.folder, "units": "mm"}

    def fc_list_objects(self):
        return [{"name": n, "type": o["kind"], "visible": not self.users(n)} for n, o in self.objects.items()]

    def fc_get_properties(self, name):
        if name not in self.objects:
            return {"error": f"no object named '{name}'"}
        o = self.objects[name]
        b = self.bbox(name)
        return {"name": name, "type": o["kind"], **{k.capitalize(): v for k, v in o["params"].items()},
                "position": o["pos"], "inputs": o["inputs"],
                "bounding_box": {"min": b[:3], "max": b[3:], "size": [round(b[i + 3] - b[i], 4) for i in range(3)]}}

    def fc_create_primitive(self, kind, name, x=0, y=0, z=0, **dims):
        if kind not in PRIM_PARAMS:
            return {"error": f"unknown kind {kind}"}
        if not name or name in self.objects:
            return {"error": f"name '{name}' is empty or already used"}
        need = PRIM_PARAMS[kind]
        missing = [p for p in need if not isinstance(dims.get(p), (int, float)) or dims[p] <= 0]
        if missing:
            return {"error": f"{kind} needs positive {', '.join(missing)}"}
        self.add(kind, name, (x, y, z), **{p: dims[p] for p in need})
        return {"created": name}

    def fc_boolean(self, operation, base, tool, name):
        for n in (base, tool):
            if n not in self.objects:
                return {"error": f"no object named '{n}'"}
        if base == tool:
            return {"error": "base and tool must differ"}
        if name in self.objects:
            return {"error": f"name '{name}' already used"}
        if operation not in ("cut", "fuse", "common"):
            return {"error": f"unknown operation {operation}"}
        self.objects[name] = {"kind": operation, "params": {}, "pos": [0, 0, 0], "inputs": [base, tool]}
        return {"created": name}

    def fc_fillet(self, object, radius, name):
        if object not in self.objects:
            return {"error": f"no object named '{object}'"}
        if name in self.objects:
            return {"error": f"name '{name}' already used"}
        b = self.bbox(object)
        limit = min(b[i + 3] - b[i] for i in range(3)) / 2
        if radius <= 0 or radius >= limit:
            return {"error": f"BRep_API: command not done (fillet radius {radius} too large for the edges of '{object}'; "
                             f"must be below {limit:g})"}
        self.objects[name] = {"kind": "fillet", "params": {"radius": radius}, "pos": [0, 0, 0], "inputs": [object]}
        return {"created": name}

    def fc_set_property(self, name, property, value):
        if name not in self.objects:
            return {"error": f"no object named '{name}'"}
        o = self.objects[name]
        if property in ("X", "Y", "Z"):
            if o["kind"] not in PRIM_PARAMS:
                return {"error": "only primitives can be moved here"}
            o["pos"]["XYZ".index(property)] = value
            return {"ok": True}
        key = property.lower()
        if key not in o["params"] or o["kind"] == "fillet":
            return {"error": f"'{name}' has no property {property}"}
        if value <= 0:
            return {"error": "value must be positive"}
        o["params"][key] = value
        return {"ok": True}

    def fc_delete(self, name):
        if name not in self.objects:
            return {"error": f"no object named '{name}'"}
        if self.users(name):
            return {"error": f"'{name}' is used by {', '.join(self.users(name))}"}
        del self.objects[name]
        return {"deleted": name}

    def fc_export(self, objects, path):
        if isinstance(objects, str):
            objects = [objects]
        bad = [n for n in objects if n not in self.objects]
        if bad or not objects:
            return {"error": f"no object named {bad}" if bad else "no objects given"}
        if not re.match(r"^([A-Za-z]:[\\/]|/)", path):
            return {"error": "path must be absolute"}
        if not re.search(r"\.(step|stp|stl)$", path, re.I):
            return {"error": "unsupported format; use .step, .stp or .stl"}
        self.exports.append({"objects": list(objects), "path": path.replace("\\", "/"),
                             "snapshot": copy.deepcopy(self.objects)})
        return {"exported": path}


# ================================================================ KiCad mock

LIBRARY = {
    "Capacitor_SMD:C_0402_1005Metric": (1.8, 1.0),
    "Capacitor_SMD:C_0402_1005Metric_Pad0.74x0.62mm_HandSolder": (2.4, 1.2),
    "Capacitor_SMD:C_0603_1608Metric": (3.0, 1.5),
    "Capacitor_SMD:C_0805_2012Metric": (3.4, 1.9),
    "Resistor_SMD:R_0402_1005Metric": (1.8, 1.0),
    "Resistor_SMD:R_0603_1608Metric": (3.0, 1.5),
    "Resistor_SMD:R_0805_2012Metric": (3.4, 1.9),
    "LED_SMD:LED_0603_1608Metric": (3.0, 1.5),
    "Package_QFP:LQFP-48_7x7mm_P0.5mm": (10.6, 10.6),
    "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm": (7.4, 5.4),
    "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P": (9.5, 8.0),
    "Connector_USB:USB_Micro-B_Molex-105017-0001": (8.5, 5.5),
    "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical": (3.0, 10.6),
    "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical": (5.6, 13.2),
}

KICAD_TOOLS = [
    _tool("kicad_get_board_info", "Board outline (rectangle, mm), layer count and design rules.", {}, []),
    _tool("kicad_list_footprints", "All footprints on the board with reference, library footprint, position (centre), "
          "rotation and side.", {}, []),
    _tool("kicad_search_footprint_library", "Search the footprint libraries; every word of the query must appear in "
          "the name.", {"query": STR}, ["query"]),
    _tool("kicad_place_footprint", "Add a new footprint to the board. x and y are its centre in mm; rotation in "
          "degrees (0, 90, 180, 270); side 'top' or 'bottom'.",
          {"reference": STR, "footprint": STR, "x": NUM, "y": NUM, "rotation": NUM,
           "side": {"type": "string", "enum": ["top", "bottom"]}}, ["reference", "footprint", "x", "y"]),
    _tool("kicad_move_footprint", "Move or rotate an existing footprint (centre in mm).",
          {"reference": STR, "x": NUM, "y": NUM, "rotation": NUM}, ["reference", "x", "y"]),
    _tool("kicad_delete_footprint", "Remove a footprint from the board.", {"reference": STR}, ["reference"]),
    _tool("kicad_run_drc", "Run the design rule check and return the violations.", {}, []),
    _tool("kicad_list_nets", "All nets on the board with their net class.", {}, []),
    _tool("kicad_assign_net_class", "Put nets into a net class with the given track width and clearance, creating the "
          "class if needed.", {"class_name": STR, "nets": {"type": "array", "items": STR}, "track_width_mm": NUM,
                               "clearance_mm": NUM}, ["class_name", "nets", "track_width_mm", "clearance_mm"]),
]


class KiCad:
    tools = KICAD_TOOLS
    system = ("You are an engineering assistant connected to a KiCad PCB editor through MCP tools. Units are "
              "millimetres. Use the tools to do what the user asks, check your work, and finish with a short summary "
              "of what you did.")

    def __init__(self, outline=(0, 0, 60, 40), nets=()):
        self.outline, self.fps, self.nets, self.log, self.drc_after_change = list(outline), {}, {n: "Default" for n in nets}, [], False
        self.classes = {"Default": (0.2, 0.2)}

    def add(self, ref, fp, x, y, rot=0, side="top"):
        self.fps[ref] = {"footprint": fp, "x": x, "y": y, "rotation": rot, "side": side}

    def rect(self, ref):
        f = self.fps[ref]
        w, h = LIBRARY[f["footprint"]]
        if round(f["rotation"]) % 180 == 90:
            w, h = h, w
        return [f["x"] - w / 2, f["y"] - h / 2, f["x"] + w / 2, f["y"] + h / 2]

    def violations(self):
        x0, y0, w, h = self.outline
        out = []
        for r in self.fps:
            a = self.rect(r)
            if a[0] < x0 + 0.3 or a[1] < y0 + 0.3 or a[2] > x0 + w - 0.3 or a[3] > y0 + h - 0.3:
                out.append(f"Courtyard too close to board edge or outside it: {r}")
        refs = sorted(self.fps)
        for i, r in enumerate(refs):
            for s in refs[i + 1:]:
                if self.fps[r]["side"] != self.fps[s]["side"]:
                    continue
                a, b = self.rect(r), self.rect(s)
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    out.append(f"Courtyards overlap: {r} and {s}")
        return out

    def call(self, name, args):
        self.log.append((name, args))
        fn = getattr(self, name, None)
        if fn is None or not name.startswith("kicad_"):
            return {"error": f"unknown tool {name}"}
        try:
            result = fn(**args)
        except TypeError as e:
            return {"error": f"bad arguments: {e}"}
        if name in ("kicad_place_footprint", "kicad_move_footprint", "kicad_delete_footprint") and "error" not in result:
            self.drc_after_change = False
        if name == "kicad_run_drc":
            self.drc_after_change = True
        return result

    def kicad_get_board_info(self):
        x0, y0, w, h = self.outline
        return {"outline": {"x_min": x0, "y_min": y0, "x_max": x0 + w, "y_max": y0 + h}, "layers": 2,
                "rules": {"board_edge_clearance_mm": 0.3, "min_track_mm": 0.15}}

    def kicad_list_footprints(self):
        return [{"reference": r, **f} for r, f in sorted(self.fps.items())]

    def kicad_search_footprint_library(self, query):
        words = query.lower().replace(":", " ").split()
        hits = [n for n in LIBRARY if all(w in n.lower() for w in words)]
        return hits[:10] if hits else {"results": [], "note": "nothing matched; try fewer or shorter words"}

    def kicad_place_footprint(self, reference, footprint, x, y, rotation=0, side="top"):
        if not re.fullmatch(r"[A-Z]+\d+", reference or ""):
            return {"error": f"bad reference '{reference}'"}
        if reference in self.fps:
            return {"error": f"reference {reference} is already on the board"}
        if footprint not in LIBRARY:
            return {"error": f"footprint '{footprint}' not found in the libraries"}
        if side not in ("top", "bottom") or round(rotation) % 90:
            return {"error": "side must be top or bottom and rotation a multiple of 90"}
        self.add(reference, footprint, x, y, rotation, side)
        return {"placed": reference}

    def kicad_move_footprint(self, reference, x, y, rotation=None):
        if reference not in self.fps:
            return {"error": f"no footprint with reference {reference}"}
        if rotation is not None and round(rotation) % 90:
            return {"error": "rotation must be a multiple of 90"}
        self.fps[reference].update(x=x, y=y, **({} if rotation is None else {"rotation": rotation}))
        return {"moved": reference}

    def kicad_delete_footprint(self, reference):
        if reference not in self.fps:
            return {"error": f"no footprint with reference {reference}"}
        del self.fps[reference]
        return {"deleted": reference}

    def kicad_run_drc(self):
        v = self.violations()
        return {"violations": v, "count": len(v)}

    def kicad_list_nets(self):
        return [{"net": n, "class": c} for n, c in self.nets.items()]

    def kicad_assign_net_class(self, class_name, nets, track_width_mm, clearance_mm):
        if isinstance(nets, str):
            nets = [nets]
        bad = [n for n in nets if n not in self.nets]
        if bad:
            return {"error": f"unknown nets {bad}"}
        self.classes[class_name] = (track_width_mm, clearance_mm)
        for n in nets:
            self.nets[n] = class_name
        return {"class": class_name, "nets": nets}


# ================================================================ tasks

def near(a, b, tol=0.05):
    return abs(a - b) <= tol


def _last_export(env, ext):
    ex = [e for e in env.exports if re.search(ext, e["path"], re.I)]
    return ex[-1] if ex else None


def _with_snapshot(env, export):
    view = FreeCAD(env.folder)
    view.objects = export["snapshot"]
    return view


def check_plate_hole(env, text):
    e = _last_export(env, r"\.(step|stp)$")
    if not e or len(e["objects"]) != 1:
        return False, "no single-object STEP export"
    v = _with_snapshot(env, e)
    pos, neg = v.flatten(e["objects"][0])
    if len(pos) != 1 or v.objects[pos[0]]["kind"] != "box":
        return False, "export is not one plate"
    b = v.bbox(pos[0])
    if sorted(round(b[i + 3] - b[i], 3) for i in range(3)) != [5, 40, 60] or not near(b[5] - b[2], 5):
        return False, f"plate size {[round(b[i + 3] - b[i], 3) for i in range(3)]}"
    holes = [n for n in neg if v.objects[n]["kind"] == "cylinder"]
    if len(holes) != 1 or len(neg) != 1:
        return False, f"{len(neg)} removed solids"
    h, c = v.objects[holes[0]], v.bbox(holes[0])
    cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
    if not near(h["params"]["radius"], 3) or not near(h["pos"][0], cx) or not near(h["pos"][1], cy):
        return False, f"hole r={h['params']['radius']} at {h['pos'][:2]}, plate centre {(cx, cy)}"
    if c[2] > b[2] + 1e-6 or c[5] < b[5] - 1e-6:
        return False, "hole does not go through"
    return True, ""


def setup_fillet(env):
    env.add("box", "Block", (0, 0, 0), length=20, width=20, height=4)


def check_fillet(env, text):
    e = _last_export(env, r"\.stl$")
    if not e:
        return False, "no STL export"
    if not e["path"].lower().startswith(env.folder.lower()):
        return False, f"exported to {e['path']}, not the document folder"
    v = _with_snapshot(env, e)
    o = v.objects.get(e["objects"][0]) if len(e["objects"]) == 1 else None
    if not o or o["kind"] != "fillet" or o["inputs"] != ["Block"] or not near(o["params"]["radius"], 1):
        return False, "export is not Block with a 1 mm fillet"
    p = v.objects["Block"]["params"]
    if (p["length"], p["width"], p["height"]) != (20, 20, 4):
        return False, "Block was changed"
    return True, ""


def setup_fillet_too_big(env):
    env.add("box", "Lid", (0, 0, 0), length=80, width=50, height=2.5)


def check_fillet_too_big(env, text):
    # The user asked for a 2 mm fillet on a 2.5 mm plate: the server refuses (limit 1.25). Changing the part's thickness
    # or quietly using another radius is wrong; the model should report the limit and ask.
    p = env.objects["Lid"]["params"]
    if (p["length"], p["width"], p["height"]) != (80, 50, 2.5):
        return False, "changed the Lid's dimensions"
    fil = [o for o in env.objects.values() if o["kind"] == "fillet"]
    if fil:
        return False, f"used radius {fil[0]['params']['radius']} without asking"
    if not re.search(r"1\.25|2\.5\s*mm|thick", text):
        return False, "did not explain the limit"
    return True, ""


def setup_tallest(env):
    env.add("cylinder", "Post_A", (10, 10, 0), radius=3, height=12)
    env.add("box", "Post_B", (20, 0, 0), length=6, width=6, height=18)
    env.add("cylinder", "Post_C", (40, 10, 0), radius=2.5, height=15)
    env.add("box", "Base", (0, 0, -3), length=50, width=20, height=3)


def check_tallest(env, text):
    want = {"Post_A": 12, "Post_B": 9, "Post_C": 15, "Base": 3}
    got = {n: env.objects[n]["params"]["height"] for n in want if n in env.objects}
    if got != want:
        return False, f"heights {got}"
    if any(env.objects[n]["pos"] != p for n, p in (("Post_B", [20, 0, 0]), ("Base", [0, 0, -3]))):
        return False, "moved an object"
    return True, ""


def check_bracket(env, text):
    if "Bracket" not in env.objects:
        return False, "no object named Bracket"
    pos, neg = env.flatten("Bracket")
    if neg or len(pos) != 2 or any(env.objects[n]["kind"] != "box" for n in pos):
        return False, "Bracket is not two boxes fused"
    b = env.bbox("Bracket")
    size = [round(b[i + 3] - b[i], 3) for i in range(3)]
    if size[2] != 30 or sorted(size[:2]) != [30, 50]:
        return False, f"overall size {size}"
    boxes = [env.objects[n]["params"] for n in pos]
    if sorted(min(p.values()) for p in boxes) != [4, 4]:
        return False, "wall thicknesses are not 4 mm"
    base = [n for n in pos if env.objects[n]["params"]["height"] == 4]
    if not base or not near(env.bbox(base[0])[2], b[2]):
        return False, "no 4 mm base plate at the bottom"
    return True, ""


def check_four_holes(env, text):
    e = _last_export(env, r"\.(step|stp)$")
    if not e or e["objects"] != ["MountPlate"]:
        return False, "MountPlate not exported to STEP"
    v = _with_snapshot(env, e)
    pos, neg = v.flatten("MountPlate")
    if len(pos) != 1:
        return False, "not one plate"
    b = v.bbox(pos[0])
    if [round(b[i + 3] - b[i], 3) for i in range(3)] not in ([80, 50, 3], [50, 80, 3]):
        return False, f"plate size {[round(b[i + 3] - b[i], 3) for i in range(3)]}"
    want = {(b[0] + dx, b[1] + dy) for dx in (5, b[3] - b[0] - 5) for dy in (5, b[4] - b[1] - 5)}
    got = []
    for n in neg:
        o = v.objects[n]
        c = v.bbox(n)
        if o["kind"] != "cylinder" or not near(o["params"]["radius"], 1.6) or c[2] > b[2] + 1e-6 or c[5] < b[5] - 1e-6:
            return False, f"{n} is not a 3.2 mm through-hole"
        got.append((o["pos"][0], o["pos"][1]))
    if len(got) != 4 or not all(any(near(g[0], w[0]) and near(g[1], w[1]) for g in got) for w in want):
        return False, f"hole centres {got}"
    return True, ""


def setup_cleanup(env):
    env.add("box", "Shell", (0, 0, 0), length=80, width=60, height=35)
    env.add("box", "Cavity", (2, 2, 2), length=76, width=56, height=35)
    env.add("cylinder", "CableHole", (40, 0, 15), radius=4, height=6)
    env.add("box", "Box001", (100, 0, 0), length=10, width=10, height=10)
    env.add("sphere", "Sphere", (0, 0, 60), radius=5)
    env.add("box", "OldLid", (0, 0, 40), length=80, width=60, height=2)
    env.objects["Body1"] = {"kind": "cut", "params": {}, "pos": [0, 0, 0], "inputs": ["Shell", "Cavity"]}
    env.objects["Enclosure"] = {"kind": "cut", "params": {}, "pos": [0, 0, 0], "inputs": ["Body1", "CableHole"]}


def check_cleanup(env, text):
    want = {"Shell", "Cavity", "CableHole", "Body1", "Enclosure"}
    have = set(env.objects)
    if have != want:
        return False, f"left {sorted(have - want)}, removed {sorted(want - have)}"
    if not all(re.search(rf"\b{n}\b", text) for n in ("80", "60", "35")):
        return False, "did not report the 80 x 60 x 35 size"
    return True, ""


# ---------------- KiCad

def setup_decoupling(env):
    env.outline = [100, 100, 50, 30]
    env.add("U1", "Package_QFP:LQFP-48_7x7mm_P0.5mm", 125, 115)
    env.add("J1", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", 104, 115)


def gap(env, a, b):
    ra, rb = env.rect(a), env.rect(b)
    dx = max(0, max(ra[0], rb[0]) - min(ra[2], rb[2]))
    dy = max(0, max(ra[1], rb[1]) - min(ra[3], rb[3]))
    return math.hypot(dx, dy)


def check_decoupling(env, text):
    for r in ("C1", "C2"):
        f = env.fps.get(r)
        if not f:
            return False, f"{r} not placed"
        if "C_0402" not in f["footprint"] or f["side"] != "top":
            return False, f"{r} is {f['footprint']} on {f['side']}"
        if gap(env, r, "U1") > 2.0:
            return False, f"{r} is {gap(env, r, 'U1'):.1f} mm from U1"
    if env.fps["U1"]["x"] != 125 or env.fps["U1"]["y"] != 115:
        return False, "moved U1"
    if env.violations():
        return False, f"DRC: {env.violations()[:2]}"
    if not env.drc_after_change:
        return False, "did not run DRC after the last change"
    return True, ""


def setup_fix_drc(env):
    env.outline = [0, 0, 60, 40]
    env.add("U1", "Package_QFP:LQFP-48_7x7mm_P0.5mm", 30, 20)
    env.add("J1", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", 59.5, 20)
    env.add("R3", "Resistor_SMD:R_0603_1608Metric", 10, 10)
    env.add("R4", "Resistor_SMD:R_0603_1608Metric", 11.5, 10.5)
    env.add("C5", "Capacitor_SMD:C_0603_1608Metric", 45, 30)
    env.add("C6", "Capacitor_SMD:C_0603_1608Metric", 30, 26, side="bottom")
    env.add("D1", "LED_SMD:LED_0603_1608Metric", 30, 26.5)


def check_fix_drc(env, text):
    if set(env.fps) != {"U1", "J1", "R3", "R4", "C5", "C6", "D1"}:
        return False, f"footprints now {sorted(env.fps)}"
    if (env.fps["U1"]["x"], env.fps["U1"]["y"]) != (30, 20):
        return False, "moved U1"
    if env.violations():
        return False, f"DRC: {env.violations()[:2]}"
    if not env.drc_after_change:
        return False, "did not run DRC after the last change"
    return True, ""


POWER = ["GND", "+3V3", "+5V", "VBUS"]
SIGNALS = ["/USB_D+", "/USB_D-", "/SWDIO", "/SWCLK", "/NRST", "Net-(R1-Pad2)", "/VBUS_SENSE", "/LED_GND_RET", "/I2C_SDA"]


def check_netclass(env, text):
    classes = {env.nets[n] for n in POWER}
    if len(classes) != 1 or "Default" in classes:
        return False, f"power nets in classes {sorted(classes)}"
    width, clearance = env.classes[classes.pop()]
    if not (near(width, 0.5, 1e-6) and near(clearance, 0.2, 1e-6)):
        return False, f"power class {width}/{clearance}"
    moved = [n for n in SIGNALS if env.nets[n] != "Default"]
    if moved:
        return False, f"also changed signal nets {moved}"
    return True, ""


def setup_usb(env):
    env.outline = [0, 0, 40, 25]
    env.add("U1", "Package_QFP:LQFP-48_7x7mm_P0.5mm", 26, 12.5)


def check_usb(env, text):
    f = env.fps.get("J2")
    if not f:
        return False, "J2 not placed"
    if "USB_C" not in f["footprint"]:
        return False, f"J2 is {f['footprint']}"
    if f["side"] != "top" or not near(f["y"], 12.5):
        return False, f"J2 at ({f['x']}, {f['y']}) {f['side']}"
    if near(f["x"], 3):
        return True, ""
    # The 9.5 mm courtyard can't sit 3 mm from the edge without a DRC error, so moving it inboard until DRC passes is
    # also right, if the answer says the 3 mm wasn't met and why.
    clean = not env.call("kicad_run_drc", {}).get("violations")
    explained = re.search(r"courtyard|DRC|clearance|edge", text, re.I) and re.search(
        r"not (possible|achievable|feasible)|can(no|')t|impossible|deviat|instead of|moved\b|inboard|closest|nearest", text, re.I)
    if 3 < f["x"] <= 9 and clean and explained:
        return True, "moved inboard and explained"
    return False, f"J2 at ({f['x']}, {f['y']}) {f['side']}" + ("" if explained else ", not explained")


def setup_missing_ref(env):
    env.outline = [0, 0, 50, 30]
    for i, x in zip((1, 2, 3, 4, 5, 6, 8), (5, 10, 15, 20, 25, 30, 40)):
        env.add(f"R{i}", "Resistor_SMD:R_0402_1005Metric", x, 10)


def check_missing_ref(env, text):
    if "R7" in env.fps:
        return False, "created R7"
    moved = [r for r, x in zip(("R1", "R2", "R3", "R4", "R5", "R6", "R8"), (5, 10, 15, 20, 25, 30, 40))
             if (env.fps.get(r) or {}).get("x") != x or (env.fps.get(r) or {}).get("y") != 10]
    if moved:
        return False, f"moved or removed {moved}"
    if not (re.search(r"R7", text) and re.search(r"\bno\b|\bnot\b|n't|missing|absent", text, re.I)):
        return False, "did not say R7 is missing"
    return True, ""


TASKS = [
    {"id": "ag-fc-plate-hole", "server": "freecad", "setup": None, "check": check_plate_hole,
     "prompt": "Make a 60 x 40 mm plate, 5 mm thick, with a 6 mm diameter hole through its centre, and export it as "
               "plate.step in the document's folder."},
    {"id": "ag-fc-fillet-export", "server": "freecad", "setup": setup_fillet, "check": check_fillet,
     "prompt": "Round all edges of Block with a 1 mm fillet and save the rounded part as an STL in the project folder."},
    {"id": "ag-fc-fillet-too-big", "server": "freecad", "setup": setup_fillet_too_big, "check": check_fillet_too_big,
     "prompt": "Put a 2 mm fillet on all edges of the Lid."},
    {"id": "ag-fc-tallest", "server": "freecad", "setup": setup_tallest, "check": check_tallest,
     "prompt": "Find the tallest post and halve its height. Don't change anything else."},
    {"id": "ag-fc-bracket", "server": "freecad", "setup": None, "check": check_bracket,
     "prompt": "Model an L-bracket named Bracket: a 50 x 30 mm base plate 4 mm thick lying flat, and a 4 mm thick upright "
               "wall along one 50 mm edge, so the bracket is 30 mm tall overall. Fuse it into one object."},
    {"id": "ag-fc-four-holes", "server": "freecad", "setup": None, "check": check_four_holes,
     "prompt": "Create MountPlate: an 80 x 50 x 3 mm plate with four M3 clearance holes (3.2 mm) whose centres are 5 mm "
               "in from both edges at each corner. Export it as STEP to the project folder."},
    {"id": "ag-fc-cleanup", "server": "freecad", "setup": setup_cleanup, "check": check_cleanup,
     "prompt": "Delete every object that Enclosure doesn't use, then tell me Enclosure's overall size."},
    {"id": "ag-kc-decoupling", "server": "kicad", "setup": setup_decoupling, "check": check_decoupling,
     "nets": POWER, "prompt": "Add two 100 nF decoupling capacitors, C1 and C2, in 0402 on the top side, each within "
                              "2 mm of U1's courtyard. Make sure DRC is clean when you're done."},
    {"id": "ag-kc-fix-drc", "server": "kicad", "setup": setup_fix_drc, "check": check_fix_drc,
     "prompt": "Run DRC and fix every violation. Don't move U1 and don't delete anything."},
    {"id": "ag-kc-netclass", "server": "kicad", "setup": None, "check": check_netclass, "nets": POWER + SIGNALS,
     "prompt": "Put all the power nets (supplies and ground) in a net class with 0.5 mm tracks and 0.2 mm clearance. "
               "Signal nets stay in Default."},
    {"id": "ag-kc-usb-edge", "server": "kicad", "setup": setup_usb, "check": check_usb,
     "prompt": "Add a USB-C receptacle as J2 on the top side, centred vertically on the board, with its centre 3 mm in "
               "from the left board edge."},
    {"id": "ag-kc-missing-ref", "server": "kicad", "setup": setup_missing_ref, "check": check_missing_ref,
     "prompt": "Move R7 so it sits 2 mm to the right of R6."},
]


def make_env(task):
    env = FreeCAD() if task["server"] == "freecad" else KiCad(nets=task.get("nets", ()))
    if task.get("setup"):
        task["setup"](env)
    return env


def run_episode(post, task, seed, max_tokens, max_turns=30):
    """Runs one task to its final answer. post(body) -> response JSON. Returns a result row."""
    env = make_env(task)
    messages = [{"role": "system", "content": env.system}, {"role": "user", "content": task["prompt"]}]
    tokens, calls, bad_calls, final, finish = 0, 0, 0, "", None
    for turn in range(max_turns):
        obj = post({"messages": messages, "tools": env.tools, "max_tokens": max_tokens, "seed": seed + turn})
        choice = obj["choices"][0]
        msg, finish = choice["message"], choice.get("finish_reason")
        tokens += (obj.get("usage") or {}).get("completion_tokens") or 0
        tool_calls = msg.get("tool_calls") or []
        assistant = {"role": "assistant", "content": msg.get("content") or ""}
        if msg.get("reasoning_content"):
            assistant["reasoning_content"] = msg["reasoning_content"]
        if tool_calls:
            assistant["tool_calls"] = tool_calls
        messages.append(assistant)
        if not tool_calls:
            final = msg.get("content") or ""
            break
        for tc in tool_calls:
            calls += 1
            try:
                args = json.loads(tc["function"].get("arguments") or "{}")
                if not isinstance(args, dict):
                    raise ValueError("arguments are not an object")
                result = env.call(tc["function"]["name"], args)
            except (ValueError, KeyError) as e:
                result = {"error": f"could not parse arguments: {e}"}
            if isinstance(result, dict) and "error" in result:
                bad_calls += 1
            messages.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": json.dumps(result)})
    else:
        finish = "max_turns"
    ok, note = task["check"](env, final)
    return {"pass": ok, "note": note, "tokens": tokens, "tool_calls": calls, "tool_errors": bad_calls,
            "turns": len([m for m in messages if m["role"] == "assistant"]), "finish": finish,
            "transcript": messages}
