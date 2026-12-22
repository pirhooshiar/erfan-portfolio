# The Four Colors: Eevee render of shots/colors (same format as out\start_biscuit.ps1). Run on the PC by hand, after the
# current render queue is done:  powershell -ExecutionPolicy Bypass -File start\start_colors.ps1
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = (Get-ChildItem shots\colors\*.json | Sort-Object Name | ForEach-Object { "shots/colors/" + $_.Name })
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --out out/eevee_colors " + ($s -join ' ') + " -- --fast --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\colors.log -RedirectStandardError out\colors.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
