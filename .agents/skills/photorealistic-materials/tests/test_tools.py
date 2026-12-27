"""File formats and command lines: GLB patching, texture recognition and checks, --help for every script."""
import io
import json
import os
import shlex
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
for folder in (SCRIPTS, ROOT / "examples" / "intermediate"):
    sys.path.insert(0, str(folder))
import check_textures  # noqa: E402
import contact_sheet  # noqa: E402
import make_textures  # noqa: E402
import materials_core as core  # noqa: E402
import patch_gltf  # noqa: E402
import texture_sets  # noqa: E402
import validate_materials  # noqa: E402


def make_glb(path, materials, binary=b"\x01\x02\x03"):
    document = {"asset": {"version": "2.0"}, "materials": materials}
    patch_gltf.write(path, document, [(0x004E4942, binary)], binary=True)


def test_glb_round_trip_and_patch(tmp_path):
    path = tmp_path / "a.glb"
    make_glb(path, [{"name": "soft_touch_plastic", "pbrMetallicRoughness": {"metallicFactor": 0},
                     "extensions": {"KHR_materials_sheen": {"sheenColorFactor": [1, 1, 1]}}},
                    {"name": "untouched", "pbrMetallicRoughness": {"roughnessFactor": 0.2}}])
    assert patch_gltf.patch_file(path, core.load_presets()) == ["soft_touch_plastic"]
    raw = path.read_bytes()
    assert struct.unpack_from("<I", raw, 8)[0] == len(raw) and len(raw) % 4 == 0
    document, others = patch_gltf.read(path)
    first, second = document["materials"]
    assert first["pbrMetallicRoughness"]["roughnessFactor"] == 0.58
    assert first["extensions"]["KHR_materials_sheen"]["sheenColorFactor"] == [0.25, 0.25, 0.25]
    assert second == {"name": "untouched", "pbrMetallicRoughness": {"roughnessFactor": 0.2}}
    assert "KHR_materials_sheen" in document["extensionsUsed"]
    assert others[0][1].startswith(b"\x01\x02\x03")


def test_patch_leaves_textured_factors_alone(tmp_path):
    document = {"materials": [{"name": "rubber", "pbrMetallicRoughness": {
        "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}}]}
    patch_gltf.patch(document, core.load_presets())
    assert set(document["materials"][0]["pbrMetallicRoughness"]) == {"baseColorTexture", "metallicRoughnessTexture"}


def test_patch_leaves_textured_extension_factors_alone():
    sheen = {"sheenColorFactor": [1, 1, 1], "sheenColorTexture": {"index": 0}}
    document = {"materials": [{"name": "soft_touch_plastic", "extensions": {"KHR_materials_sheen": sheen}}]}
    patch_gltf.patch(document, core.load_presets())
    assert sheen["sheenColorFactor"] == [1, 1, 1] and sheen["sheenRoughnessFactor"] == 0.35


def test_validator_reads_glb_and_warns_about_missing_roughness(tmp_path, capsys):
    path = tmp_path / "b.glb"
    make_glb(path, [{"name": "lost", "pbrMetallicRoughness": {"metallicFactor": 0, "baseColorFactor": [.5] * 4}}])
    assert validate_materials.main([str(path), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert [f["code"] for f in report["findings"]] == ["default-roughness"]
    assert validate_materials.main([str(path), "--strict"]) == 1


def test_validator_exit_codes(tmp_path):
    assert validate_materials.main([]) == 0
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")
    assert validate_materials.main([str(bad)]) == 2


@pytest.mark.parametrize("name,role,space,convention", [
    ("Steel_BaseColor.png", "base_color", "sRGB", None),
    ("brick-albedo-2k.jpg", "base_color", "sRGB", None),
    ("metal_plate_Base_Color.png", "base_color", "sRGB", None),
    ("metal_plate_Roughness.png", "roughness", "Non-Color", None),
    ("x_Metalness.tif", "metallic", "Non-Color", None),
    ("x_NormalGL.png", "normal", "Non-Color", "OPENGL"),
    ("x_nor_dx.png", "normal", "Non-Color", "DIRECTX"),
    ("x_Normal.png", "normal", "Non-Color", None),
    ("x_arm.png", "orm", "Non-Color", None),
    ("x_Ambient_Occlusion.png", "ao", "Non-Color", None),
    ("x_emissive.exr", "emission", "Linear Rec.709", None),
    ("SteelBaseColor.png", "base_color", "sRGB", None),
    ("Steel_NormalDirectX.png", "normal", "Non-Color", "DIRECTX"),
    ("SteelOcclusionRoughnessMetallic.png", "orm", "Non-Color", None),
    ("Metal032_2K-JPG_Color.jpg", "base_color", "sRGB", None),
    ("x_gloss.png", "gloss", "Non-Color", None),
])
def test_classify(name, role, space, convention):
    assert texture_sets.classify(name) == {"role": role, "colour_space": space, "convention": convention}


def test_classify_rejects_other_files():
    assert texture_sets.classify("notes.txt") is None
    assert texture_sets.classify("metal_plate_preview.png") is None
    assert texture_sets.classify("x_metallicRoughness.png") is None


def test_duplicate_role_is_an_error(tmp_path):
    for name in ("a_roughness.png", "b_rough.png"):
        (tmp_path / name).write_bytes(b"x")
    with pytest.raises(ValueError):
        texture_sets.scan(tmp_path)


def test_clean_and_broken_sets(tmp_path):
    pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    make_textures.make(tmp_path / "good", 128)
    make_textures.make(tmp_path / "bad", 128, broken=True)
    good = check_textures.check_set(tmp_path / "good")
    assert not [f for f in good if f["level"] in ("error", "warn")]
    assert any("OPENGL" in f["message"] for f in good)
    bad = check_textures.check_set(tmp_path / "bad")
    assert {(f["level"], f["map"]) for f in bad} >= {("error", "base_color"), ("warn", "metallic"),
                                                     ("error", "normal")}


def test_grey_alpha_and_mixed_sizes(tmp_path):
    image = pytest.importorskip("PIL.Image")
    pytest.importorskip("numpy")
    image.new("LA", (16, 16), (245, 255)).save(tmp_path / "a_basecolor.png")
    image.new("L", (8, 8), 255).save(tmp_path / "a_metallic.png")
    image.new("L", (16, 16), 128).save(tmp_path / "a_normal.png")
    found = check_textures.check_set(tmp_path)
    assert not [f for f in found if f["map"] == "base_color"]  # bright metal, not over-bright dielectric
    assert ("error", "normal") in {(f["level"], f["map"]) for f in found}


def test_contact_sheet(tmp_path):
    image = pytest.importorskip("PIL.Image")
    for name in ("a", "b", "c"):
        image.new("RGB", (80, 60), (200, 40, 40)).save(tmp_path / f"{name}.png")
    items = [{"file": f"{n}.png", "label": n} for n in "abc"]
    (tmp_path / "manifest.json").write_text(json.dumps({"items": items}), encoding="utf-8")
    width, height = contact_sheet.build(tmp_path, tmp_path / "s.png", columns=2, cell=160)
    assert width == 320 and height > 240


COMMANDS = sorted(p for p in SCRIPTS.glob("*.py") if p.name not in ("validate.py", "materials_core.py"))
COMMANDS += [ROOT / "examples" / "intermediate" / "make_textures.py",
             ROOT / "examples" / "intermediate" / "render_panel.py",
             ROOT / "examples" / "intermediate" / "make_sheet.py",
             ROOT / "examples" / "advanced" / "product_closeup.py"]


@pytest.mark.parametrize("script", COMMANDS, ids=lambda p: p.name)
def test_help(script):
    done = subprocess.run([sys.executable, str(script), "--help"], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    assert "usage" in done.stdout.lower()


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
@pytest.mark.parametrize("name", ["render.mjs", "measure_anisotropy.mjs"])
def test_node_help(name):
    script = ROOT / "examples" / "advanced" / "three" / name
    done = subprocess.run(["node", str(script), "--help"], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and "usage" in done.stdout


# Blender tests. Set BLENDER_RUNNER to a wrapper command, or put blender on PATH.
RUNNER = shlex.split(os.environ.get("BLENDER_RUNNER", "")) or (
    [shutil.which("blender"), "-b", "-t", "4"] if shutil.which("blender") else [])
needs_blender = pytest.mark.skipif(not RUNNER, reason="Blender not available")


def blender(script, *args):
    command = [*RUNNER, "--factory-startup", "--python-exit-code", "1", "--python", str(script), "--", *map(str, args)]
    done = subprocess.run(command, capture_output=True, text=True, timeout=3600, encoding="utf-8", errors="replace")
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-2000:]
    return done.stdout


@needs_blender
def test_blender_build_export_and_validate(tmp_path):
    out = tmp_path / "m.glb"
    blender(SCRIPTS / "build_materials.py", "--export-glb", out)
    document, _ = patch_gltf.read(out)
    by_name = {m["name"]: m for m in document["materials"]}
    assert set(by_name) == set(core.load_presets())
    assert by_name["glossy_plastic"]["extensions"]["KHR_materials_ior"]["ior"] == 1.49
    assert by_name["clear_glass"]["extensions"]["KHR_materials_volume"]["attenuationColor"] == [0.86, 0.97, 0.92]
    assert validate_materials.main([str(out)]) == 0


@needs_blender
def test_blender_optics(tmp_path):
    report_path = tmp_path / "optics.json"
    blender(SCRIPTS / "measure_optics.py", "--only", "reflectance", "transmission", "absorption", "anisotropy",
            "--out", report_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    for row in report["reflectance"]:
        assert row["measured"] == pytest.approx(row["expected"], abs=2e-3)
    assert report["transmission"]["measured_through"] == pytest.approx(0.5, abs=5e-3)
    absorbed = report["absorption"]
    assert absorbed["converted_with_absorption_for_blender"] == pytest.approx([0.2, 0.6, 0.9], abs=3e-3)
    along = report["anisotropy"]["anisotropy_0.8"]
    turned = report["anisotropy"]["rotation_0.25"]
    assert along["spread_along_tangent_px"] > 2 * along["spread_across_tangent_px"]
    assert turned["spread_across_tangent_px"] > 2 * turned["spread_along_tangent_px"]


@needs_blender
def test_blender_loads_texture_set_with_colour_spaces(tmp_path):
    pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    make_textures.make(tmp_path / "set", 128)
    out = blender(SCRIPTS / "load_texture_set.py", "--folder", tmp_path / "set", "--name", "panel")
    start = out.index('{\n  "material"')
    report, _ = json.JSONDecoder().raw_decode(out[start:])
    spaces = {role: info["colour_space"] for role, info in report["maps"].items()}
    assert spaces == {"base_color": "sRGB", "roughness": "Non-Color", "metallic": "Non-Color",
                      "height": "Non-Color", "normal": "Non-Color"}


@needs_blender
def test_blender_packed_gloss_and_directx_branches(tmp_path):
    image = pytest.importorskip("PIL.Image")
    folder = tmp_path / "packed"
    folder.mkdir()
    for name, colour in (("p_BaseColor", (120, 120, 120)), ("p_ORM", (255, 128, 0)), ("p_Gloss", (90, 90, 90)),
                         ("p_Normal_DX", (128, 200, 230))):
        image.new("RGB", (8, 8), colour).save(folder / f"{name}.png")
    blend = tmp_path / "p.blend"
    out = blender(SCRIPTS / "load_texture_set.py", "--folder", folder, "--ao", "multiply", "--blend", blend,
                  "--export-glb", tmp_path / "p.glb")
    assert blend.stat().st_size > 0
    assert "warning: the glTF exporter ignores the DirectX convention" in out
    # The exported normal map is still DirectX: its green channel was not flipped.
    document, chunks = patch_gltf.read(tmp_path / "p.glb")
    index = document["textures"][document["materials"][0]["normalTexture"]["index"]]["source"]
    view = document["bufferViews"][document["images"][index]["bufferView"]]
    start = view.get("byteOffset", 0)
    exported = image.open(io.BytesIO(chunks[0][1][start:start + view["byteLength"]])).convert("RGB")
    assert exported.getpixel((4, 4))[1] == pytest.approx(200, abs=3)


def test_glb_validation_takes_class_from_presets(tmp_path):
    screen = core.gltf_material("display_glass", core.load_presets()["display_glass"])
    make_glb(tmp_path / "s.glb", [screen])
    assert validate_materials.main([str(tmp_path / "s.glb")]) == 0
    make_glb(tmp_path / "u.glb", [dict(screen, name="unknown_black")])
    assert validate_materials.main([str(tmp_path / "u.glb")]) == 1
