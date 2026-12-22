# Short King: Eevee render of shots/king (116 shots) on the PC. Same format as out\start_biscuit.ps1.
# Needs a pull first (cast/v2, assets/king/*.glb, shots/king). Start it only after Biscuit has finished.
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = (Get-ChildItem shots\king\*.json | Sort-Object Name | ForEach-Object { "shots/king/" + $_.Name })
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 600 --out out/eevee_king " + ($s -join ' ') + " -- --fast --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\king.log -RedirectStandardError out\king.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
