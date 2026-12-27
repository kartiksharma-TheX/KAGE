# Fundamentals: the numbers behind a believable surface

## The model in one paragraph

Blender's Principled BSDF, glTF and `MeshPhysicalMaterial` share one idea. Light meets an interface and some reflects (Fresnel), spread by microscopic slopes (roughness). What enters a metal is absorbed immediately, so a metal has only its reflection, and that reflection is coloured. What enters a dielectric scatters back out (diffuse colour), passes through (transmission) or scatters under the surface. Layers on top (coat, sheen) take their share first.

## Dielectric or metal

| | Dielectric | Metal |
|---|---|---|
| Metallic | 0 | 1 |
| Base Color means | diffuse or transmitted colour | reflectance at normal incidence (F0) |
| F0 comes from | IOR: 0.02 to 0.05 | Base Color: roughly 0.5 to 1.0 |
| Reflection colour | white (tintable) | the metal's colour |
| Painted, oxidised, rusty, dirty | treat as dielectric | only where bare metal shows |

Anodised aluminium is the awkward case: a dyed oxide film (a dielectric) over metal. Metallic 1 with the dye in Base Color is the practical model because it keeps the coloured, directional reflection that makes anodise read as metal, and it survives glTF. Validators must allow a dark reflectance for it; this skill calls the class `tinted_metal`.

## IOR and F0

F0 = ((n - 1) / (n + 1))^2, and back: n = (1 + sqrt(F0)) / (1 - sqrt(F0)).

| Medium | IOR (about 589 nm) | F0 | Source note |
|---|---|---|---|
| Water | 1.33 | 0.020 | |
| Acrylic (PMMA) | 1.49 | 0.039 | |
| Generic default | 1.50 | 0.040 | glTF and Blender default |
| Soda-lime and borosilicate glass | 1.52 | 0.043 | |
| Polycarbonate | 1.585 | 0.051 | |
| Sapphire | 1.76 | 0.076 | camera and watch covers |
| Diamond | 2.42 | 0.172 | |

Rubber and ABS are commonly given values between 1.5 and 1.55; no primary source for a specific figure was checked, so the presets use 1.5.

Blender's **Specular IOR Level** scales F0: 0.5 leaves it as the IOR says, 0 removes the reflection, 1 doubles it. For a target F0, level = 0.5 x target / F0(IOR). A single-layer anti-reflective cover glass at about 1 percent is level 0.12 at IOR 1.5. glTF calls the same control `specularFactor` = 2 x level, with anything above 1 moved into `specularColorFactor`.

## Base colour (albedo) limits, linear

| Value | Linear | sRGB 8-bit | Meaning |
|---|---|---|---|
| Hard floor | 0.013 | 30 | Adobe's tolerant and Filament's tolerant minimum |
| Normal floor | 0.032 | 50 | strict minimum; charcoal and fresh asphalt are near 0.04 |
| Ceiling | 0.87 | 240 | fresh snow is 0.8 to 0.9 |

Why it matters: in a path tracer a base colour of 0.95 bounces light almost forever and flattens shading; a base of 0.001 cannot be lit, so the object becomes a silhouette with highlights.

Luminance for checking: Y = 0.2126 R + 0.7152 G + 0.0722 B on linear values.

## Metal reflectance, linear RGB

| Metal | R, G, B | |
|---|---|---|
| Silver | 0.99, 0.985, 0.974 | |
| Aluminium | 0.916, 0.923, 0.924 | edge (F82) tint 0.91, 0.94, 0.96 |
| Gold | 1.0, 0.77, 0.31 to 0.34 | red can compute above 1; clamp |
| Copper | 0.93 to 0.96, 0.62 to 0.64, 0.52 to 0.54 | |
| Brass | 0.91, 0.78, 0.42 | |
| Chromium | 0.65, 0.69, 0.70 | |
| Stainless steel | 0.67, 0.64, 0.60 | |
| Iron | 0.53, 0.51, 0.49 | darkest common bare metal |

Values are from physicallybased.info (CC0) and Lagarde's table; they differ by a few percent between sources because alloy and measurement differ. These are linear. Typing them into a hex field, which expects sRGB, darkens the metal badly.

Blender's metallic lobe uses the F82-tint model: **Specular Tint** on a metal tints the reflection near grazing angles, not head-on.

## Roughness

Perceptual 0 to 1; the microfacet width is its square, so steps near 0 matter far more than steps near 1.

| Roughness | Reads as |
|---|---|
| 0.0 to 0.05 | mirror, polished glass |
| 0.05 to 0.2 | gloss paint, polished plastic |
| 0.2 to 0.4 | satin, brushed metal |
| 0.4 to 0.65 | matte, soft-touch, bead blast |
| 0.65 to 1.0 | rubber, paper, clay |

Real-time shading on half-precision hardware needs a floor near 0.089 or highlights sparkle and break.

## Layers

- **Coat**: a second, clear reflection (lacquer, clear anodise surface, ceramic). Its roughness is independent, which is how orange-peel over metallic paint works. Blender allows Coat IOR and Coat Tint; glTF fixes IOR at 1.5 with no tint.
- **Sheen**: a soft lobe that brightens at grazing angles (fabric, dust, velvet-like paint). Weight above about 0.3 on a hard product reads as dust.
- **Transmission**: replaces diffuse. Roughness blurs both the reflection and what is seen through.
- **Thin film**: interference colour, 100 to 1000 nm (heat tint on steel, oil, lens coatings).
- **Emission**: at strength 1 an emitter has exactly its colour in scene-linear light; the view transform then decides what reaches the file.

## Colour spaces

| Data | Encoding | Blender setting |
|---|---|---|
| Base colour, emission, specular and sheen colour | sRGB | sRGB |
| Roughness, metallic, AO, height, normal, opacity, ORM | linear data | Non-Color |
| EXR colour | scene linear | Linear Rec.709 |

A roughness of 0.5 stored as data and read as sRGB becomes 0.21: a satin part turns glossy.
