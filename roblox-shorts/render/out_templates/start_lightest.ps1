# The Lightest House: Eevee render of shots/lightest (97 shots) on the PC. Same flow as start_king.ps1.
# Needs a pull first (assets/lightest/*.glb, shots/lightest). Queue folder name: lightest. Then the edit:
# py -3 edit.py shots/edit_lightest.json --shots out/eevee_lightest --voice <narration.mp3> --words shots/lightest_src/lw.json --music assets/music/private/numbers.mp3 --out out/lightest.mp4
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = (Get-ChildItem shots\lightest\*.json | Sort-Object Name | ForEach-Object { "shots/lightest/" + $_.Name })
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 600 --out out/eevee_lightest " + ($s -join ' ') + " -- --fast --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\lightest.log -RedirectStandardError out\lightest.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
