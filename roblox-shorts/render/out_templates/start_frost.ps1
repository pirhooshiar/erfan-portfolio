# Frost Man ("In This Town, If You Shiver, the Frost Man Hears You"): Eevee render of shots/frost (89 shots) on the PC.
# Same format as start_king.ps1. Needs a pull first (assets/frost/*.glb + cast.json, shots/frost).
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = (Get-ChildItem shots\frost\*.json | Sort-Object Name | ForEach-Object { "shots/frost/" + $_.Name })
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 600 --out out/eevee_frost " + ($s -join ' ') + " -- --fast --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\frost.log -RedirectStandardError out\frost.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
