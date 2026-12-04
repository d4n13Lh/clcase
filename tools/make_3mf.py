"""Bambu Studio project files (.3mf) for print jobs, from the STLs in build/stl.

Run:  uv run python tools/make_3mf.py [JOB ...]      (default: every job)
Writes build/3mf/<JOB>.3mf: the job's plates with their objects arranged,
X1C 0.4 nozzle, 0.20mm Standard, Textured PEI plate, the job's filaments in
AMS slots 1, 2, ... Multi-material parts (the power button's translucent core
+ black sleeve) are one object with a part per filament, on a plate of their
own so the single-material parts don't add filament swaps to every layer. The
purge volumes are rough (dark to light 550 mm³, else 150-180): let Bambu
Studio recalculate them (Flushing volumes) if you change colours. Modifier
parts (the mesh coupon's) carry their settings in the file, as if added in
Bambu Studio with Add modifier > Load.

Uses the Bambu Studio flatpak's command line (com.bambulab.BambuStudio). Its
system presets inherit from parent and template files, which the command line
does not resolve, so they are flattened here first. Open the result in Bambu
Studio and map the slots to your AMS when sending.
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STL = ROOT / "build" / "stl"
OUT = ROOT / "build" / "3mf"
APP = "com.bambulab.BambuStudio"

MACHINE = "Bambu Lab X1 Carbon 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X1C"
BED = "Textured PEI Plate"
# filament: (system preset, colour shown in Bambu Studio)
PETG_CF = ("Bambu PETG-CF @BBL X1C 0.4 nozzle", "#2B2B2B")
PETG_BLACK = ("Bambu PETG HF @BBL X1C", "#000000")
PETG_CLEAR_GREEN = ("Bambu PETG Translucent @BBL X1C", "#39FF14")

# mesh modifier (PLAN §5, front plate): the volume prints as gyroid with one wall
# closing its edges and no top or bottom layers, so the mesh shows on both faces
def mesh(density):
    return {"wall_loops": "1", "top_shell_layers": "0", "bottom_shell_layers": "0",
            "sparse_infill_pattern": "gyroid", "sparse_infill_density": f"{density}%"}


# job: [(plate name, [(object name, [part, ...]), ...]), ...]
# part: (stl, filament) or (stl, filament, settings) for a modifier with its settings
JOBS = {
    "T03": [
        ("T03 front mesh, gyroid 25 % and 35 %", [
            ("T03 mesh 25 %", [("coupon_mesh", PETG_CF), ("coupon_mesh_modifier", PETG_CF, mesh(25))]),
            ("T03 mesh 35 %", [("coupon_mesh", PETG_CF), ("coupon_mesh_modifier", PETG_CF, mesh(35))]),
        ]),
    ],
    "T05": [
        ("T05 PETG-CF parts", [
            ("T05 island (cover)", [("coupon_button_island", PETG_CF)]),
            ("T05 plate", [("coupon_button_plate", PETG_CF)]),
            ("T05 switch holder", [("button_switch_holder", PETG_CF)]),
            ("T05 button retainer", [("button_retainer", PETG_CF)]),
        ]),
        ("T05 power button (2 materials)", [
            ("T05 power button (core + sleeve)", [("light_power_button", PETG_CLEAR_GREEN), ("power_button_sleeve", PETG_BLACK)]),
        ]),
    ],
}


def profiles():
    loc = subprocess.run(["flatpak", "info", "--show-location", APP], capture_output=True, text=True, check=True).stdout.strip()
    return Path(loc) / "files" / "share" / "BambuStudio" / "profiles" / "BBL"


def flatten(kind, name, index={}):
    """The system preset `name` of `kind` (machine / process / filament) with its
    `inherits` chain and `include` templates merged in (parent, templates, own keys)."""
    if kind not in index:
        index[kind] = {}
        for f in (profiles() / kind).rglob("*.json"):
            d = json.loads(f.read_text())
            if "name" in d:
                index[kind][d["name"]] = d
    own = index[kind][name]
    cfg = flatten(kind, own["inherits"]) if own.get("inherits") else {}
    for inc in own.get("include", []):
        cfg.update(flatten(kind, inc))
    cfg.update({k: v for k, v in own.items() if k not in ("inherits", "include")})
    return cfg


def _light(colour):
    r, g, b = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.5


def _modifier(text, obj, stl, settings):
    """model_settings.config with the part loaded from stl in object obj made a
    modifier carrying settings."""
    import re
    head = f'<metadata key="name" value="{obj}"/>'
    i = text.index(head)
    j = text.index("</object>", i)
    block = text[i:j]
    m = re.search(rf'<part id="\d+" subtype="normal_part"[^>]*>(?:(?!</part>).)*?key="source_file" value="{stl}.stl".*?</part>', block, re.S)
    assert m, f"{stl} not found in {obj}"
    part = m.group(0).replace('subtype="normal_part"', 'subtype="modifier_part"', 1)
    lines = "".join(f'      <metadata key="{k}" value="{v}"/>\n' for k, v in settings.items())
    part = part.replace("      <mesh_stat", lines + "      <mesh_stat", 1)
    return text[:i] + block[:m.start()] + part + block[m.end():] + text[j:]


def build(job):
    plates = JOBS[job]
    objects = [o for _, objs in plates for o in objs]   # assemble index = position in this list + 1
    work = OUT / job
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    fils = []                                            # AMS slots in order of first use
    for _, parts in objects:
        for _, f, *_ in parts:
            if f not in fils:
                fils.append(f)

    def preset(kind, name, file):
        cfg = flatten(kind, name)
        cfg["inherits"] = ""
        (work / file).write_text(json.dumps(cfg, indent=1))
        return str(work / file)

    settings = [preset("machine", MACHINE, "machine.json"), preset("process", PROCESS, "process.json")]
    filaments = [preset("filament", f[0], f"filament_{i + 1}.json") for i, f in enumerate(fils)]

    plate_list, k = [], 0                                # parts of one object share an assemble index (>= 1)
    for plate, objs in plates:
        entries = []
        for _, parts in objs:
            k += 1
            for stl, f, *_ in parts:
                path = STL / f"{stl}.stl"
                if not path.exists():
                    sys.exit(f"{path} missing: run uv run python -m cad.assembly first")
                entries.append({"path": str(path), "count": 1, "filaments": [fils.index(f) + 1], "assemble_index": [k],
                                "pos_x": [0.0], "pos_y": [0.0], "pos_z": [0.0]})
        plate_list.append({"plate_name": plate, "need_arrange": True, "objects": entries})
    (work / "assemble.json").write_text(json.dumps({"plates": plate_list}, indent=1))

    raw = work / "raw.3mf"
    r = subprocess.run(["flatpak", "run", f"--command=bambu-studio", APP, "--debug", "1",
                        "--load-assemble-list", str(work / "assemble.json"),
                        "--load-settings", ";".join(settings), "--load-filaments", ";".join(filaments),
                        "--export-3mf", raw.name, "--outputdir", str(work)], capture_output=True, text=True)
    result = json.loads((work / "result.json").read_text()) if (work / "result.json").exists() else {}
    if not raw.exists():
        sys.exit(f"Bambu Studio failed ({r.returncode}): {result.get('error_string', '')}\n{r.stdout[-2000:]}{r.stderr[-2000:]}")

    # finish: object names, filament colours, plate type
    dest = OUT / f"{job}.3mf"
    with zipfile.ZipFile(raw) as zin, zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/model_settings.config":
                text = data.decode()
                for k, (name, parts) in enumerate(objects):
                    text = text.replace(f'<metadata key="name" value="assemble_{k + 1}"/>', f'<metadata key="name" value="{name}"/>', 1)
                    for stl, _, *mod in parts:
                        if mod:
                            text = _modifier(text, name, stl, mod[0])
                data = text.encode()
            elif item.filename == "Metadata/project_settings.config":
                cfg = json.loads(data)
                n = len(fils)
                cfg["filament_colour"] = [f[1] for f in fils]
                cfg["curr_bed_type"] = BED
                cfg["filament_map"] = ["1"] * n             # one extruder
                cfg["flush_volumes_matrix"] = [str(0 if i == j else 550 if _light(fils[j][1]) and not _light(fils[i][1])
                                                   else 180 if _light(fils[i][1]) else 150) for i in range(n) for j in range(n)]
                cfg["flush_volumes_vector"] = ["140"] * (2 * n)
                data = json.dumps(cfg, indent=4).encode()
            zout.writestr(item, data)
    return dest, fils, result


def check(dest):
    """Objects, their parts and filaments, the printer and the bed, read back from the file."""
    import re
    with zipfile.ZipFile(dest) as z:
        ms = z.read("Metadata/model_settings.config").decode()
        cfg = json.loads(z.read("Metadata/project_settings.config"))
    out = []
    plate_of = {}
    for pl in re.findall(r"<plate>(.*?)</plate>", ms, re.S):
        pname = re.search(r'key="plater_name" value="([^"]*)"', pl).group(1)
        for oid in re.findall(r'key="object_id" value="(\d+)"', pl):
            plate_of[oid] = pname
    for oid, obj in re.findall(r"<object id=\"(\d+)\">(.*?)</object>", ms, re.S):
        head = obj.split("<part", 1)[0]
        name = re.search(r'key="name" value="([^"]*)"', head).group(1)
        obj_ext = re.search(r'key="extruder" value="(\d+)"', head)
        parts = []
        for part in re.findall(r"<part .*?</part>", obj, re.S):
            ext = re.search(r'key="extruder" value="(\d+)"', part) or obj_ext
            pname = re.search(r'key=.name. value=.([^\"]*).', part).group(1)
            if 'subtype="modifier_part"' in part:
                sets = re.findall(r'key="(wall_loops|top_shell_layers|bottom_shell_layers|sparse_infill_pattern|sparse_infill_density)" value="([^"]*)"', part)
                parts.append(f"{pname} (modifier: " + ", ".join(f"{k} {v}" for k, v in sets) + ")")
            else:
                parts.append(f"{pname} (slot {ext.group(1) if ext else 1})")
        out.append(f"  [{plate_of.get(oid, '?')}] {name}: " + ", ".join(parts))
    area = cfg["printable_area"]
    out.append(f"  printer {cfg['printer_settings_id']}, bed {area[2]}, {cfg['curr_bed_type']}, process {cfg['print_settings_id']}")
    out.append("  slots: " + ", ".join(f"{i + 1} {n} ({t})" for i, (n, t) in enumerate(zip(cfg["filament_settings_id"], cfg["filament_type"]))))
    return out


def slice_check(dest):
    """Slice every plate of the finished file with Bambu Studio (nothing kept): proves it loads and slices."""
    work = OUT / dest.stem
    res = work / "result.json"
    res.unlink(missing_ok=True)
    r = subprocess.run(["flatpak", "run", "--command=bambu-studio", APP, "--debug", "1", "--slice", "0",
                        "--export-3mf", "sliced_check.3mf", "--outputdir", str(work), str(dest)], capture_output=True, text=True)
    result = json.loads(res.read_text()) if res.exists() else {}
    ok = result.get("return_code") == 0
    reason = "" if ok else f": {result.get('error_string', '')} " + " ".join(
        ln for ln in (r.stdout + r.stderr).splitlines() if "match" in ln or "error" in ln.lower())[-400:]
    return f"  slices in Bambu Studio: {'ok' if ok else 'FAILED'}{reason}"


def main():
    jobs = sys.argv[1:] or list(JOBS)
    for job in jobs:
        dest, fils, _ = build(job)
        print(f"Wrote {dest}")
        print("\n".join(check(dest)))
        print(slice_check(dest))


if __name__ == "__main__":
    main()
