#!/usr/bin/env python3
"""Pure material logic: colour maths, preset loading, plausibility rules, glTF and Three.js mapping.

No Blender or third-party imports, so every rule here is testable in plain Python.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

PRESETS = Path(__file__).resolve().parent.parent / "templates" / "materials.json"
CLASSES = ("metal", "tinted_metal", "dielectric", "glass", "screen", "emissive")

# Principled BSDF defaults in Blender 5.3 for the sockets the presets use.
DEFAULTS = {
    "Base Color": [0.8, 0.8, 0.8], "Metallic": 0.0, "Roughness": 0.5, "IOR": 1.5, "Alpha": 1.0,
    "Diffuse Roughness": 0.0, "Specular IOR Level": 0.5, "Specular Tint": [1.0, 1.0, 1.0],
    "Anisotropic": 0.0, "Anisotropic Rotation": 0.0, "Transmission Weight": 0.0,
    "Coat Weight": 0.0, "Coat Roughness": 0.03, "Coat IOR": 1.5, "Coat Tint": [1.0, 1.0, 1.0],
    "Sheen Weight": 0.0, "Sheen Roughness": 0.5, "Sheen Tint": [1.0, 1.0, 1.0],
    "Emission Color": [1.0, 1.0, 1.0], "Emission Strength": 0.0,
}
COLOUR_SOCKETS = {"Base Color", "Specular Tint", "Coat Tint", "Sheen Tint", "Emission Color"}

# Linear reflectance bounds. sRGB 30, 50 and 240 are the limits in Adobe's PBR guide and Filament.
DIELECTRIC_HARD_MIN = 0.0129   # sRGB 30
DIELECTRIC_SOFT_MIN = 0.0319   # sRGB 50
DIELECTRIC_HARD_MAX = 0.871    # sRGB 240
METAL_HARD_MIN = 0.40          # sRGB 170, the low end in Filament
METAL_SOFT_MIN = 0.456         # sRGB 180, the low end in Adobe's guide
REALTIME_MIN_ROUGHNESS = 0.089  # Filament's clamp for half-precision shading


def srgb_to_linear(v: float) -> float:
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def linear_to_srgb(v: float) -> float:
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def hex_to_linear(text: str) -> list[float]:
    text = text.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        raise ValueError(f"expected a six-digit hex colour, got {text!r}")
    return [srgb_to_linear(int(text[i:i + 2], 16) / 255) for i in (0, 2, 4)]


def luminance(rgb) -> float:
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def f0_from_ior(ior: float, outside: float = 1.0) -> float:
    return ((ior - outside) / (ior + outside)) ** 2


def ior_from_f0(f0: float) -> float:
    if not 0 <= f0 < 1:
        raise ValueError("F0 must be in [0, 1)")
    root = math.sqrt(f0)
    return (1 + root) / (1 - root)


def specular_level_for_f0(target_f0: float, ior: float = 1.5) -> float:
    """Specular IOR Level that gives target_f0; 0.5 leaves the IOR's own F0 unchanged."""
    return 0.5 * target_f0 / f0_from_ior(ior)


def absorption_for_blender(color, distance_m: float) -> tuple[list[float], float]:
    """Volume Absorption colour and density that transmit `color` after `distance_m`.

    Blender's node absorbs (1 - colour) * density per metre; glTF and Three.js define the colour that
    survives `distance` (Beer-Lambert). Copying one into the other is only right for faint tints.
    """
    if distance_m <= 0:
        raise ValueError("distance must be greater than zero")
    sigma = [-math.log(max(c, 1e-6)) / distance_m for c in color]
    density = max(sigma)
    if density <= 0:
        return [1.0, 1.0, 1.0], 0.0
    return [1.0 - s / density for s in sigma], density


def gltf_anisotropy(roughness: float, anisotropic: float) -> tuple[float, float]:
    """glTF (roughness, anisotropyStrength) with the same highlight widths as Cycles.

    With alpha = roughness^2, Cycles widens one axis and narrows the other: alpha / k and alpha * k, where
    k = sqrt(1 - 0.9 * anisotropic). glTF keeps alpha across the highlight and only widens along it:
    mix(alpha, 1, strength^2). The same number in both slots gives a much longer highlight in glTF.
    """
    alpha, k = roughness ** 2, math.sqrt(1 - 0.9 * anisotropic)
    narrow, wide = alpha * k, min(alpha / k, 1.0)
    if narrow >= 1:
        return 1.0, 0.0
    return math.sqrt(narrow), math.sqrt((wide - narrow) / (1 - narrow))


def blender_anisotropy(roughness: float, strength: float) -> tuple[float, float]:
    """Inverse of gltf_anisotropy: Cycles (roughness, anisotropic). Clamps where Cycles cannot stretch as far."""
    narrow = roughness ** 2
    if narrow <= 0:
        return roughness, 0.0
    wide = narrow + (1 - narrow) * strength ** 2
    return (narrow * wide) ** 0.25, min((1 - narrow / wide) / 0.9, 1.0)


def load_presets(path: Path | str = PRESETS) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("materials"), dict):
        raise ValueError(f"{Path(path).name}: expected schema 1 with a 'materials' object")
    return data["materials"]


def resolved(material: dict) -> dict:
    """Principled values with defaults filled in."""
    values = dict(DEFAULTS)
    values.update(material.get("principled", {}))
    return values


def check_material(name: str, material: dict, target: str = "offline") -> list[dict]:
    """Return findings as {level, material, code, message}; level is error, warn or info."""
    out: list[dict] = []

    def add(level: str, code: str, message: str) -> None:
        out.append({"level": level, "material": name, "code": code, "message": message})

    cls = material.get("class")
    if cls not in CLASSES:
        add("error", "class", f"class must be one of {', '.join(CLASSES)}; got {cls!r}")
        return out
    given = material.get("principled", {})
    for key, value in given.items():
        if key not in DEFAULTS:
            add("error", "socket", f"{key!r} is not a supported Principled BSDF socket")
            continue
        if key in COLOUR_SOCKETS:
            if not (isinstance(value, list) and len(value) in (3, 4)
                    and all(isinstance(c, (int, float)) and math.isfinite(c) for c in value)):
                add("error", "type", f"{key} must be a list of three linear numbers")
                return out
            if any(c < 0 for c in value) or (key != "Emission Color" and any(c > 1 for c in value)):
                add("error", "range", f"{key} must lie in 0..1 (linear); found {value}")
        elif not (isinstance(value, (int, float)) and math.isfinite(value)):
            add("error", "type", f"{key} must be a finite number")
            return out
        elif key not in ("IOR", "Coat IOR", "Emission Strength") and not 0 <= value <= 1:
            add("error", "range", f"{key} must lie in 0..1; found {value}")
    if any(f["code"] in ("socket", "range") for f in out):
        return out

    wear = material.get("wear", {})
    for size, amount in (("smudge_m", "smudge_roughness"), ("grain_m", "grain_bump_m"),
                         ("streak_m", "streak_roughness"), ("streak_m", "streak_stretch")):
        if size in wear and (not wear[size] > 0 or amount not in wear):
            add("error", "wear", f"wear.{size} must be above 0 and needs wear.{amount}")
    attenuation = material.get("attenuation")
    if attenuation is not None:
        colour = attenuation.get("color", [])
        if len(colour) != 3 or not all(0 < c <= 1 for c in colour) or not attenuation.get("distance_m", 0) > 0:
            add("error", "attenuation", "attenuation needs color (three linear numbers above 0, up to 1) and "
                "distance_m above 0")
        if not material.get("thickness_m", 0) > 0:
            add("warn", "attenuation", "attenuation without thickness_m is lost in glTF: a thin wall absorbs nothing")

    v = resolved(material)
    metallic, rough = v["Metallic"], v["Roughness"]
    base = luminance(v["Base Color"])
    srgb = round(linear_to_srgb(min(max(base, 0), 1)) * 255)

    if 0.05 < metallic < 0.95:
        add("warn", "metallic-mid", f"Metallic {metallic} is neither metal nor dielectric; use 0 or 1 and blend "
            "with a mask texture where a surface is partly covered")
    if cls in ("metal", "tinted_metal") and metallic < 0.95:
        add("error", "metal-not-metallic", f"class {cls} needs Metallic 1; found {metallic}")
    if cls in ("dielectric", "glass", "screen") and metallic > 0.05:
        add("error", "dielectric-metallic", f"class {cls} needs Metallic 0; found {metallic}")

    if cls == "dielectric":
        if base < DIELECTRIC_HARD_MIN - 1e-9:
            add("error", "albedo-low", f"base colour {base:.4f} linear (sRGB {srgb}) is below sRGB 30")
        elif base < DIELECTRIC_SOFT_MIN - 1e-9:
            add("warn", "albedo-dark", f"base colour sRGB {srgb} is below 50; only charcoal-like surfaces are this dark")
        if base > DIELECTRIC_HARD_MAX:
            add("error", "albedo-high", f"base colour {base:.3f} linear (sRGB {srgb}) is above sRGB 240; "
                "fresh snow is the ceiling")
    elif cls == "metal":
        if base < METAL_HARD_MIN:
            add("error", "metal-dark", f"bare metal reflectance {base:.3f} (sRGB {srgb}) is below sRGB 170; "
                "tag it tinted_metal if it is anodised, oxidised or dyed")
        elif base < METAL_SOFT_MIN:
            add("warn", "metal-dim", f"metal reflectance sRGB {srgb} is under 180; check it is not a dirty value")

    ior = v["IOR"]
    if ior < 1.0:
        add("error", "ior", f"IOR {ior} is below 1")
    elif cls in ("dielectric", "glass", "screen") and not 1.3 <= ior <= 1.8:
        add("warn", "ior-unusual", f"IOR {ior} is outside 1.3..1.8; correct only for gems, ice-like or exotic media")
    if not 1.0 <= v["Coat IOR"] <= 2.42:
        add("error", "coat-ior", f"Coat IOR {v['Coat IOR']} is outside 1..2.42")

    if cls in ("dielectric", "glass", "screen") and abs(v["Specular IOR Level"] - 0.5) > 1e-6:
        add("info", "specular-level", f"Specular IOR Level {v['Specular IOR Level']} sets F0 to "
            f"{2 * v['Specular IOR Level'] * f0_from_ior(ior):.4f}; justify it (cavity mask, AR coating)")
    if v["Transmission Weight"] > 0 and metallic >= 0.95:
        add("error", "metal-transmission", "transmission has no effect on a metal")
    if cls == "glass" and v["Transmission Weight"] < 0.9:
        add("warn", "glass-opaque", "glass normally has Transmission Weight 1; tint it with base colour or absorption")
    if v["Emission Strength"] < 0:
        add("error", "emission", "Emission Strength cannot be negative")

    if rough < 0.02 and cls not in ("glass", "screen"):
        add("warn", "mirror", f"Roughness {rough} is a flawless mirror; real products sit above 0.02")
    if target == "realtime":
        if rough < REALTIME_MIN_ROUGHNESS:
            add("warn", "realtime-aliasing", f"Roughness {rough} is under {REALTIME_MIN_ROUGHNESS}; "
                "expect sparkling highlights on mobile half-precision shading")
        if v["Transmission Weight"] > 0:
            add("info", "realtime-transmission", "transmission costs an extra render of the opaque scene in Three.js")
    return out


def gltf_material(name: str, material: dict) -> dict:
    """glTF 2.0 material JSON (factors only) with the KHR extensions that the values need."""
    v = resolved(material)
    ext: dict = {}
    pbr = {
        "baseColorFactor": [*v["Base Color"][:3], v["Alpha"]],
        "metallicFactor": v["Metallic"],
        "roughnessFactor": v["Roughness"],
    }
    if abs(v["IOR"] - 1.5) > 1e-6 and v["Metallic"] < 1:
        ext["KHR_materials_ior"] = {"ior": v["IOR"]}
    level, tint = v["Specular IOR Level"], v["Specular Tint"][:3]
    if v["Metallic"] < 1 and (abs(level - 0.5) > 1e-6 or tint != [1.0, 1.0, 1.0]):
        factor = 2 * level
        ext["KHR_materials_specular"] = {
            "specularFactor": min(factor, 1.0),
            "specularColorFactor": [c * max(factor, 1.0) for c in tint],
        }
    if v["Transmission Weight"] > 0:
        ext["KHR_materials_transmission"] = {"transmissionFactor": v["Transmission Weight"]}
        if material.get("thickness_m", 0) > 0:
            volume = {"thicknessFactor": material["thickness_m"]}
            attenuation = material.get("attenuation")
            if attenuation:
                volume["attenuationColor"] = attenuation["color"]
                volume["attenuationDistance"] = attenuation["distance_m"]
            ext["KHR_materials_volume"] = volume
    if v["Coat Weight"] > 0:
        ext["KHR_materials_clearcoat"] = {
            "clearcoatFactor": v["Coat Weight"], "clearcoatRoughnessFactor": v["Coat Roughness"]}
    if v["Sheen Weight"] > 0:
        ext["KHR_materials_sheen"] = {
            "sheenColorFactor": [c * v["Sheen Weight"] for c in v["Sheen Tint"][:3]],
            "sheenRoughnessFactor": v["Sheen Roughness"]}
    if v["Anisotropic"] > 0:
        pbr["roughnessFactor"], strength = gltf_anisotropy(v["Roughness"], v["Anisotropic"])
        ext["KHR_materials_anisotropy"] = {
            "anisotropyStrength": strength,
            "anisotropyRotation": v["Anisotropic Rotation"] * 2 * math.pi}
    out: dict = {"name": name, "pbrMetallicRoughness": pbr}
    if v["Emission Strength"] > 0:
        colour = v["Emission Color"][:3]
        peak = max(colour) * v["Emission Strength"]
        if peak > 1:
            out["emissiveFactor"] = [c / max(colour) for c in colour]
            ext["KHR_materials_emissive_strength"] = {"emissiveStrength": peak}
        else:
            out["emissiveFactor"] = [c * v["Emission Strength"] for c in colour]
    if ext:
        out["extensions"] = ext
    return out


def gltf_losses(material: dict) -> list[str]:
    """What glTF cannot carry for this material."""
    v = resolved(material)
    lost = []
    if v["Coat Weight"] > 0 and abs(v["Coat IOR"] - 1.5) > 1e-6:
        lost.append(f"Coat IOR {v['Coat IOR']}: glTF clearcoat is fixed at 1.5")
    if v["Coat Weight"] > 0 and v["Coat Tint"][:3] != [1.0, 1.0, 1.0]:
        lost.append("Coat Tint: glTF clearcoat has no tint")
    if v["Metallic"] >= 1 and v["Specular Tint"][:3] != [1.0, 1.0, 1.0]:
        lost.append("metal edge tint (F82): core glTF metals have none")
    if v["Diffuse Roughness"] > 0:
        lost.append("Diffuse Roughness: no ratified glTF extension")
    if material.get("wear"):
        lost.append("procedural wear nodes: bake them to textures before export")
    return lost


def three_material(name: str, material: dict) -> dict:
    """Parameters for THREE.MeshPhysicalMaterial. Colours are linear: set them with LinearSRGBColorSpace."""
    v = resolved(material)
    mapped = gltf_material(name, material)
    g = mapped.get("extensions", {})
    params = {
        "name": name, "color": v["Base Color"][:3], "metalness": v["Metallic"],
        "roughness": mapped["pbrMetallicRoughness"]["roughnessFactor"],
    }
    if v["Metallic"] < 1:
        params["ior"] = min(max(v["IOR"], 1.0), 2.333)
    if "KHR_materials_specular" in g:
        params["specularIntensity"] = g["KHR_materials_specular"]["specularFactor"]
        params["specularColor"] = g["KHR_materials_specular"]["specularColorFactor"]
    if "KHR_materials_transmission" in g:
        params["transmission"] = v["Transmission Weight"]
    if "KHR_materials_volume" in g:
        volume = g["KHR_materials_volume"]
        params["thickness"] = volume["thicknessFactor"]
        if "attenuationColor" in volume:
            params["attenuationColor"] = volume["attenuationColor"]
            params["attenuationDistance"] = volume["attenuationDistance"]
    if v["Coat Weight"] > 0:
        params["clearcoat"] = v["Coat Weight"]
        params["clearcoatRoughness"] = v["Coat Roughness"]
    if v["Sheen Weight"] > 0:
        params["sheen"] = v["Sheen Weight"]
        params["sheenColor"] = v["Sheen Tint"][:3]
        params["sheenRoughness"] = v["Sheen Roughness"]
    if v["Anisotropic"] > 0:
        params["anisotropy"] = g["KHR_materials_anisotropy"]["anisotropyStrength"]
        params["anisotropyRotation"] = g["KHR_materials_anisotropy"]["anisotropyRotation"]
    if v["Emission Strength"] > 0:
        params["emissive"] = v["Emission Color"][:3]
        params["emissiveIntensity"] = v["Emission Strength"]
    if v["Diffuse Roughness"] > 0:
        params["diffuseRoughness"] = v["Diffuse Roughness"]
    return params


def from_gltf(entry: dict) -> dict:
    """Turn a glTF material entry back into a preset-shaped dict so it can be checked (factors only)."""
    pbr = entry.get("pbrMetallicRoughness", {})
    ext = entry.get("extensions", {})
    base = pbr.get("baseColorFactor", [1, 1, 1, 1])
    p = {
        "Base Color": list(base[:3]),
        "Alpha": base[3] if len(base) > 3 else 1.0,
        "Metallic": pbr.get("metallicFactor", 1.0),
        "Roughness": pbr.get("roughnessFactor", 1.0),
    }
    if "KHR_materials_ior" in ext:
        p["IOR"] = ext["KHR_materials_ior"].get("ior", 1.5)
    if "KHR_materials_anisotropy" in ext:
        p["Roughness"], p["Anisotropic"] = blender_anisotropy(
            p["Roughness"], ext["KHR_materials_anisotropy"].get("anisotropyStrength", 0.0))
    if "KHR_materials_transmission" in ext:
        p["Transmission Weight"] = ext["KHR_materials_transmission"].get("transmissionFactor", 0.0)
    if "KHR_materials_clearcoat" in ext:
        p["Coat Weight"] = ext["KHR_materials_clearcoat"].get("clearcoatFactor", 0.0)
        p["Coat Roughness"] = ext["KHR_materials_clearcoat"].get("clearcoatRoughnessFactor", 0.0)
    if p["Metallic"] >= 0.95:
        cls = "tinted_metal" if luminance(p["Base Color"]) < METAL_HARD_MIN else "metal"
    elif p.get("Transmission Weight", 0) > 0:
        cls = "glass"
    else:
        cls = "dielectric"
    textured = [k for k in ("baseColorTexture", "metallicRoughnessTexture") if k in pbr]
    return {"class": cls, "principled": p, "textured": textured}
