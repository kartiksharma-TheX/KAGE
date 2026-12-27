# Quality control

## Values

- [ ] `validate_materials.py` on the preset or GLB: 0 errors; every warning has a written reason.
- [ ] Every material has Metallic 0 or 1, or a mask.
- [ ] Dielectric base colour luminance between 0.013 and 0.87 linear; bare metal above 0.40.
- [ ] IOR taken from a table, not guessed; Specular IOR Level 0.5 unless justified.

## Textures

- [ ] `check_textures.py`: no errors.
- [ ] Metallic pixels between 0.1 and 0.9: under 5 percent.
- [ ] Roughness standard deviation at least 0.01 where a map is used at all.
- [ ] Normal convention known and matching the height map.
- [ ] Data maps Non-Color (read it from the loader report, not from memory).
- [ ] At least 4 texels per millimetre on surfaces seen in close-up.

## Look

- [ ] Ball sheet: each material identifiable without its label.
- [ ] Highlight shape matches reference (size, edge softness, direction).
- [ ] No pattern or repeat visible at hero framing; some imperfection visible as highlight variation at 100 percent zoom.
- [ ] Sharp edges have a bevel (0.2 to 1 mm on handheld products) so they catch a highlight.
- [ ] Moving the key light by 45 degrees breaks nothing: no black patches in glass, no sparkle.
- [ ] Noise in glass and coated materials is below visibility after denoising; no fireflies.

## Delivery

- [ ] GLB validated after patching; no `default-roughness` warning.
- [ ] Losses from `gltf_losses()` reviewed and accepted in writing.
- [ ] Target-engine render placed beside the reference under the same environment and tone mapper.
- [ ] Brand or UI colours sampled from the final file: within 2 of 255 per channel when the brief requires exactness.
- [ ] Materials are named meaningfully, with no `.001` duplicates.
