# Eevee path: third-party assets

Only CC0 assets are used; none are committed (they go to the git-ignored `blender/textures/`).
`python blender/fetch_textures.py` downloads them and writes `blender/textures/CREDITS.txt` with the exact asset pages
it picked (first candidate that exists, else a keyword match).

| slot | source (Poly Haven, CC0, https://polyhaven.com/license) | used on |
|---|---|---|
| grass | https://polyhaven.com/a/aerial_grass_rock (fallbacks: leafy_grass, forrest_ground_01) | grass field, hills |
| paving | https://polyhaven.com/a/cobblestone_floor_001 (fallbacks: cobblestone_floor_03, cobblestone_square_01, patterned_paving_02) | the plaza |
| brick | https://polyhaven.com/a/red_brick_03 (fallbacks: red_bricks_04, brick_wall_001) | house walls (detail only, palette colour kept) |
| wood | https://polyhaven.com/a/wood_table_001 (fallbacks: wood_floor_deck, brown_planks_03) | benches, planters, hay (detail only) |
| sky HDRI (optional, `--hdri`) | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky (fallback: kloppenheim_06_puresky) | world light instead of the toon sky |

The default sky, clouds, sun, haze and the procedural fallbacks are built in Blender nodes (no downloads).
