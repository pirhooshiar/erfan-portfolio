# Two Giants on New Year's (Script 2, 2026-12-22): every giants shot in LOOK V2 (--look2, 16 samples) into
# out\eevee_giants_v2. Needs a pull first (new assets in assets/giants, shots in shots/giants, a small eevee_shot.py
# change: actors with "shadow": false cast no shadow - the cake giant's clue).
# Then the edit (music is passed at edit time and is never committed):
#   py -3 edit.py shots/edit_giants.json --shots out/eevee_giants_v2 --voice <narration.mp3> --words shots/giants_src/gw.json --music assets/music/private/numbers.mp3 --out out/giants.mp4
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$env:PLAYWRIGHT_BROWSERS_PATH = "C:\Users\epirh\Blokko\pw-browsers"
$s = Get-ChildItem shots\giants\*.json | ForEach-Object { "shots/giants/" + $_.Name }
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 900 --out out/eevee_giants_v2 " + ($s -join ' ') + " -- --look2 --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\giants_look2.log -RedirectStandardError out\giants_look2.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
