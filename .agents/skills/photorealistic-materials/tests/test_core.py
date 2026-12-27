"""Known-answer tests for the colour maths, plausibility rules and glTF / Three.js mapping."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import materials_core as core  # noqa: E402

PRESETS = core.load_presets()


def codes(material, **kwargs):
    return {(f["level"], f["code"]) for f in core.check_material("m", material, **kwargs)}


def mat(cls, **principled):
    return {"class": cls, "principled": {k.replace("_", " "): v for k, v in principled.items()}}


def test_colour_conversions():
    assert core.srgb_to_linear(0.5) == pytest.approx(0.214041, abs=1e-6)
    assert core.linear_to_srgb(0.214041) == pytest.approx(0.5, abs=1e-5)
    assert core.hex_to_linear("#FF0000") == [1.0, 0.0, 0.0]
    assert round(core.linear_to_srgb(core.DIELECTRIC_HARD_MIN) * 255) == 30
    assert round(core.linear_to_srgb(core.DIELECTRIC_SOFT_MIN) * 255) == 50
    assert round(core.linear_to_srgb(core.DIELECTRIC_HARD_MAX) * 255) == 240
    with pytest.raises(ValueError):
        core.hex_to_linear("#FFF")


@pytest.mark.parametrize("ior,f0", [(1.0, 0.0), (1.333, 0.02037), (1.5, 0.04), (2.42, 0.17238)])
def test_f0(ior, f0):
    assert core.f0_from_ior(ior) == pytest.approx(f0, abs=2e-5)
    assert core.ior_from_f0(core.f0_from_ior(ior)) == pytest.approx(ior)


@pytest.mark.parametrize("roughness,amount", [(0.32, 0.8), (0.25, 0.4), (0.5, 1.0), (0.3, 0.0)])
def test_anisotropy_conversion_keeps_both_highlight_widths(roughness, amount):
    rough, strength = core.gltf_anisotropy(roughness, amount)
    k = math.sqrt(1 - 0.9 * amount)                                     # Cycles
    along = rough ** 2 + (1 - rough ** 2) * strength ** 2               # KHR_materials_anisotropy
    assert (along, rough ** 2) == pytest.approx((roughness ** 2 / k, roughness ** 2 * k))
    assert core.blender_anisotropy(rough, strength) == pytest.approx((roughness, amount))


def test_specular_level():
    assert core.specular_level_for_f0(0.04, 1.5) == pytest.approx(0.5)
    assert core.specular_level_for_f0(0.01, 1.5) == pytest.approx(0.125)


def test_absorption_matches_measured_blender_behaviour():
    target, distance = [0.2, 0.6, 0.9], 0.1
    color, density = core.absorption_for_blender(target, distance)
    # Blender: T = exp(-(1 - colour) * density * distance)
    survived = [math.exp(-(1 - c) * density * distance) for c in color]
    assert survived == pytest.approx(target)
    assert core.absorption_for_blender([1, 1, 1], 0.1) == ([1.0, 1.0, 1.0], 0.0)
    with pytest.raises(ValueError):
        core.absorption_for_blender(target, 0)


def test_bundled_presets_are_plausible():
    findings = [f for name, m in PRESETS.items() for f in core.check_material(name, m)]
    assert [f for f in findings if f["level"] in ("error", "warn")] == []
    assert len(PRESETS) == 10


@pytest.mark.parametrize("material,expected", [
    (mat("dielectric", Base_Color=[0.001, 0.001, 0.001]), ("error", "albedo-low")),
    (mat("dielectric", Base_Color=[0.02, 0.02, 0.02]), ("warn", "albedo-dark")),
    (mat("dielectric", Base_Color=[0.95, 0.95, 0.95]), ("error", "albedo-high")),
    (mat("metal", Metallic=1, Base_Color=[0.2, 0.2, 0.2]), ("error", "metal-dark")),
    (mat("metal", Metallic=1, Base_Color=[0.43, 0.43, 0.43]), ("warn", "metal-dim")),
    (mat("metal", Metallic=0.0), ("error", "metal-not-metallic")),
    (mat("dielectric", Metallic=0.5), ("warn", "metallic-mid")),
    (mat("dielectric", IOR=0.9), ("error", "ior")),
    (mat("dielectric", IOR=2.4), ("warn", "ior-unusual")),
    (mat("dielectric", Roughness=1.4), ("error", "range")),
    (mat("dielectric", Roughness=0.0), ("warn", "mirror")),
    (mat("dielectric", Specular_IOR_Level=0.1), ("info", "specular-level")),
    (mat("metal", Metallic=1, Transmission_Weight=1), ("error", "metal-transmission")),
    (mat("glass", Base_Color=[1, 1, 1]), ("warn", "glass-opaque")),
    ({"class": "metal", "principled": {"Metallic": 1}, "wear": {"smudge_m": 0.02}}, ("error", "wear")),
    ({"class": "glass", "attenuation": {"color": [0, 0.5, 1], "distance_m": 0.1}}, ("error", "attenuation")),
    ({"class": "glass", "attenuation": {"color": [0.2, 0.5, 1], "distance_m": 0.1}}, ("warn", "attenuation")),
    ({"class": "wood"}, ("error", "class")),
    (mat("dielectric", Specular=0.5), ("error", "socket")),
    ({"class": "dielectric", "principled": {"Base Color": "#ff0000"}}, ("error", "type")),
])
def test_rules(material, expected):
    assert expected in codes(material)


def test_tinted_metal_may_be_dark():
    assert not any(level == "error" for level, _ in codes(mat("tinted_metal", Metallic=1, Base_Color=[0.02] * 3)))


def test_realtime_target_flags_sharp_surfaces():
    sharp = mat("dielectric", Roughness=0.05)
    assert ("warn", "realtime-aliasing") in codes(sharp, target="realtime")
    assert ("warn", "realtime-aliasing") not in codes(sharp)


def test_gltf_mapping():
    soft = core.gltf_material("s", PRESETS["soft_touch_plastic"])["extensions"]["KHR_materials_sheen"]
    assert soft["sheenColorFactor"] == [0.25, 0.25, 0.25]  # weight folded into colour
    glass = core.gltf_material("g", PRESETS["clear_glass"])["extensions"]
    assert glass["KHR_materials_ior"]["ior"] == 1.52
    assert glass["KHR_materials_volume"]["attenuationColor"] == [0.86, 0.97, 0.92]
    steel = core.gltf_material("b", PRESETS["brushed_steel"])["extensions"]["KHR_materials_anisotropy"]
    assert steel["anisotropyRotation"] == pytest.approx(math.pi / 2)
    assert steel["anisotropyStrength"] == pytest.approx(0.3838, abs=1e-3)
    assert "extensions" not in core.gltf_material("p", mat("dielectric"))
    plastic = core.gltf_material("p", PRESETS["glossy_plastic"])
    assert plastic["extensions"]["KHR_materials_ior"]["ior"] == 1.49
    assert "KHR_materials_ior" not in core.gltf_material("a", PRESETS["polished_aluminium"]).get("extensions", {})


def test_specular_above_half_moves_into_colour_factor():
    spec = core.gltf_material("m", mat("dielectric", Specular_IOR_Level=1.0))["extensions"]["KHR_materials_specular"]
    assert spec == {"specularFactor": 1.0, "specularColorFactor": [2.0, 2.0, 2.0]}


def test_emission_strength_extension():
    hot = core.gltf_material("m", mat("emissive", Emission_Color=[0.5, 0.25, 0.0], Emission_Strength=8.0))
    assert hot["emissiveFactor"] == [1.0, 0.5, 0.0]
    assert hot["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] == 4.0


def test_losses_are_named():
    text = " ".join(core.gltf_losses(PRESETS["anodised_black"]))
    assert "Coat IOR" in text and "wear" in text


def test_three_mapping():
    steel = core.three_material("b", PRESETS["brushed_steel"])
    assert steel["anisotropy"] == pytest.approx(0.3838, abs=1e-3) and "ior" not in steel
    assert steel["roughness"] == pytest.approx(0.2327, abs=1e-3)
    glass = core.three_material("g", PRESETS["clear_glass"])
    assert glass["transmission"] == 1.0 and glass["thickness"] == 0.1 and glass["attenuationDistance"] == 0.1
    soft = core.three_material("s", PRESETS["soft_touch_plastic"])
    assert soft["sheen"] == 0.25 and soft["sheenColor"] == [1.0, 1.0, 1.0]


@pytest.mark.parametrize("name", list(PRESETS))
def test_round_trip_through_gltf_stays_clean(name):
    back = core.from_gltf(core.gltf_material(name, PRESETS[name]))
    if PRESETS[name]["class"] == "screen":
        back["class"] = "screen"  # glTF carries no class; validate_materials.py restores it by name
    assert back["principled"]["Roughness"] == pytest.approx(PRESETS[name]["principled"].get("Roughness", 0.5))
    assert back["principled"].get("Anisotropic", 0) == pytest.approx(PRESETS[name]["principled"].get("Anisotropic", 0))
    assert not any(f["level"] == "error" for f in core.check_material(name, back))


def test_recorded_measurements_match_the_formulas():
    report = json.loads((ROOT / "assets" / "previews" / "optics.json").read_text(encoding="utf-8"))
    for row in report["reflectance"]:
        assert row["measured"] == pytest.approx(row["expected"], abs=2e-3)
    assert report["transmission"]["measured_through"] == pytest.approx(report["transmission"]["base_colour"], abs=5e-3)


def test_published_mapping_table_is_current():
    import export_mappings

    text = (ROOT / "references" / "interchange.md").read_text(encoding="utf-8")
    assert export_mappings.markdown(PRESETS) in text
