# House Defends You in LOOK V2 (blender/look2.py): Roblox material library, raytraced "Future lighting", light pools,
# rim light, haze, auto depth of field, motion blur, grade. Same format as start_house_fix.ps1. Needs a pull first.
# Renders every House shot (+ the thumbnail shot thumb_cheek_scream) into out\eevee_house_v2 (the old out\eevee_house
# stays as it is, so the old cut can still be rebuilt). --rebake: poses.js gained cheek_scream and 5 shots changed
# (xb02 scream, xi02 bucket, xj02 marbles, xj03 paint can, xl02 feather pillow), so every bake is made fresh.
# No --fast: --look2 turns raytracing back on. Expect ~2.5-4x the old per-frame time.
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = Get-ChildItem shots\house\*.json | ForEach-Object { "shots/house/" + $_.Name }
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 900 --out out/eevee_house_v2 " + ($s -join ' ') + " -- --look2 --samples 16 --rebake"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\house_look2.log -RedirectStandardError out\house_look2.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
