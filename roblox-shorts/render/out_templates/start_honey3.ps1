# Honey Cup v3: render every shot of shots/honey3 with Eevee (2 workers, 16 samples) into out/eevee_honey3
# Needs a pull first (web/poses.js crawl + sit_cheer, assets/honey3/*.glb, shots/honey3). Start it only after the current render has finished.
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$s = (Get-ChildItem shots\honey3\*.json | Sort-Object Name | ForEach-Object { "shots/honey3/" + $_.Name })
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 600 --out out/eevee_honey3 " + ($s -join ' ') + " -- --fast --samples 16"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\honey3.log -RedirectStandardError out\honey3.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
