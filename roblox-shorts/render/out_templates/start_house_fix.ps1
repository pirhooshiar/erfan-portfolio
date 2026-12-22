# House Defends You: re-render ONLY the fixed shots (10) on the PC. Same format as start_king.ps1.
# Needs a pull first. Fixes: new hook frame (xa00_hook), dad/mom out of the car, mailbox, fence and path lanterns (x1b, xc03),
# legs out of the side/coffee tables (xs01, xt01), continuity lamp levels (xr02, xs04, xz02, x4b, x5a). "polish": false on all
# of them so the motion matches the old render. Old frames, MP4s and bakes are deleted first: --skip-existing would keep the
# old frames and the cached bake (out\bake\<shot>) would replay the OLD positions; --rebake also forces a fresh bake.
Set-Location C:\Users\epirh\Blokko\repo\roblox-shorts\render
$names = @("xa00_hook", "x1b_drove_back", "xc03_nobody", "xs01_hand", "xt01_ran", "xr02_so_cold", "xs04_my_turn", "xz02_melt", "x4b_goodnight", "x5a_said_back")
foreach ($n in $names) {
  if (Test-Path "out\eevee_house\$n") { Remove-Item "out\eevee_house\$n" -Recurse -Force }
  if (Test-Path "out\eevee_house\$n.mp4") { Remove-Item "out\eevee_house\$n.mp4" -Force }
  if (Test-Path "out\bake\$n") { Remove-Item "out\bake\$n" -Recurse -Force }
}
$s = @("shots/house/xa00_hook.json", "shots/house/x1b_drove_back.json", "shots/house/xc03_nobody.json", "shots/house/xs01_hand.json", "shots/house/xt01_ran.json", "shots/house/xr02_so_cold.json", "shots/house/xs04_my_turn.json", "shots/house/xz02_melt.json", "shots/house/x4b_goodnight.json", "shots/house/x5a_said_back.json")
"shots $($s.Count)"
$blender = '"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"'
$a = "-3 blender/eevee_parallel.py --blender $blender --workers 2 --stall 600 --out out/eevee_house " + ($s -join ' ') + " -- --fast --samples 16 --rebake"
$p = Start-Process -FilePath py -ArgumentList $a -WorkingDirectory (Get-Location) -RedirectStandardOutput out\house_fix.log -RedirectStandardError out\house_fix.err -WindowStyle Hidden -PassThru
"pid $($p.Id)"
