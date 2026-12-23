# In This Town, Every Morning, One Kid Is Secretly the Thief: Eevee look2 render of shots/role (101 shots) on the PC.
# Same flow as start_house_look2.ps1. Needs a pull first (assets/role/*.glb, shots/role). Queue folder name: role.
# Then the edit (numbers.mp3 is private, never committed):
# py -3 edit.py shots/edit_role.json --shots out/eevee_role_v2 --voice <narration.mp3> --words shots/role_src/rw.json --music assets/music/private/numbers.mp3 --out out/role.mp4
$env:PLAYWRIGHT_BROWSERS_PATH = "C:\Users\epirh\Blokko\pw-browsers"
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = Get-ChildItem shots\role\*.json | Sort-Object Name | ForEach-Object { "shots/role/" + $_.Name }
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 900 --out out/eevee_role_v2 " + ($s -join ' ') + " -- --look2 --samples 16 --rebake"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\role_v2.log -RedirectStandardError out\role_v2.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
