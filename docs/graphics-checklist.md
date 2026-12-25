# The graphics checklist

Owner, 2026-12-25: "Not only adding the art style is good, adding it properly is the best thing." Every shot is checked
three ways by `python -m autopilot graphcheck jobs/<id>/job.json jobs/<id>/out/final.mp4` (reads `jobs/<id>/plan.json`
when the run made one). Output: `out/graphcheck.json`, the sheet `out/graphcheck.jpg` (each shot's frame with every check
green, amber or red, plus blue "eye" lines to judge by looking) and a `graphics:` line. Red is fixed before posting;
qa.json's `graphics_red` question records it.

## 1. The style's own needs (from its light kind)

| Light kind | Exposure (mean luma) | Contrast | Saturation | Texture / grain | Also expected |
|---|---|---|---|---|---|
| Physical 3D | 0.30-0.68 | >= 0.42 | 0.18-0.62 | surface texture >= 4 | warm key, cooler shadows; depth of field on close-ups |
| Layered paper | 0.40-0.80 | >= 0.32 | 0.15-0.58 | paper texture >= 5, grain >= 1.2 | no glow; drop shadows between layers |
| Painted | 0.30-0.78 | >= 0.34 | 0.15-0.62 | brush texture >= 6 | warm-cool split in the paint |
| Emissive (neon, screens, night) | 0.05-0.38 | >= 0.45 | 0.20-0.85 | | bloom halo around the brightest parts |
| Film / archive | 0.22-0.66 | >= 0.40 | <= 0.30 | grain >= 1.5 | darker corners (vignette) |
| Flat graphic | 0.25-0.85 | >= 0.35 | 0.22-0.85 | clean: noise <= 2.5 | no glow; crisp edges |
| Dream | 0.45-0.88 | >= 0.20 | 0.10-0.52 | | soft bloom |

Motion energy has a range per kind too (calm paper styles move less than neon or flat motion graphics).

## 2. The Short's hot words

The plan gives each beat its techniques and hot words (`light.techniques`, `hot_words`); a scene may add
`"hot_words": [...]`. Measured from the frames: Emission + bloom / neon glow (halo), Film grain, Paper grain /
fibres / brush strokes / procedural textures / displacement (texture), Particle system / dust (moving specks), Depth of
field / bokeh / tilt-shift / tiny world / rack focus (sharp subject, soft background), Vignette, Chiaroscuro (very high
contrast), Night (dark), Golden hour / sunset / candlelight / firelight (warm), Blue hour / underwater (cool), Push in /
pull back / pan / track / orbit / fly through (the camera moves), Handheld (small shake), Locked (still camera).
Everything else becomes an eye line on the sheet (soft shadows, ambient occlusion, planar reflection, volumetric light,
rim light, fractal trees, alpha masking, flow map, squash and stretch, anticipation, overshoot, follow-through, match
cut, morph...).

## 3. Picture quality, whatever the style: what raises it and what lowers it

| Check | Lowers quality | Raises quality | Measured as |
|---|---|---|---|
| Highlights | white shirts, lamps, skies burnt to pure white (detail gone) | a highlight roll-off; keep whites at 92-96% | % of frame above 98.5% luma (<= 3%) |
| Shadows | crushed black blobs where shapes disappear | lifted, coloured shadows (cool fill); AO for contact | % below 2% luma (<= 6%; 30% for night) |
| Saturation | grey, washed-out frames; or neon-burnt colour that clips | one strong accent on a calmer palette | p95 saturation >= 0.35; burnt <= 4% |
| Colour cast | an accidental tint over everything (orange room AND orange shadows) | a deliberate grade that the style or a hot word asks for | Lab a*/b* in midtones (<= 22, or 40 when meant) |
| Hue harmony | a rainbow of unrelated colours | 2-3 hue families plus one accent | hue spread <= 3.4 bits |
| Grading | flat warm-on-warm; grade jumping between shots of the same look | warm key + cool shadows, kept across a sequence | warm-cool split >= 2 (b*); jump <= 14 |
| Sharpness | soft, upscaled or over-blurred plates | rendered at size, sharp subject | Laplacian variance >= 40 |
| Noise | muddy noise in flat areas (low samples, dark renders) | clean renders; grain added on purpose, evenly | fine-detail noise in flat areas <= 3 |
| Banding | stepped skies and gradients | 10-bit-ish gradients, a touch of dither or grain | flat-step pattern in smooth areas <= 0.25 |
| Compression | 8x8 blocks in dark gradients | enough bitrate, grain kept fine | block-edge energy <= 1.25 |
| Texture | plastic CG with no surface | grain, fibres, wear, procedural detail, displacement | mid-scale texture energy |
| Motion | frames frozen for over 1.2 s; stutter (repeated frames) | something always moving; eased, smooth camera | longest still stretch; repeated-frame share |
| Ved in the set | pasted look: brighter or richer than the set, no shadow | lit and graded like the shot, contact shadow on its floor | brightness and saturation gap to the set; dark band under his feet |

Thresholds were set on the channel's own December Shorts; adjust them in `autopilot/graphcheck.py` (`KIND` and the
checks) when the owner's taste says otherwise.
