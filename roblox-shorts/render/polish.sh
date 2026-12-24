#!/bin/bash
# polish.sh <in.mp4> <out.mp4> <dark|wide|story|sun|snow|warm>: finishing pass on a rendered look2 shot (AgX comes out greyish):
# brighter mids, richer colour, crisper detail, soft glow on the highlights. Output is a near-lossless shot for edit.py.
G=0.35
case $3 in
  wide)  C="curves=all='0/0 0.15/0.15 0.35/0.26 0.7/0.56 1/1',vibrance=0.35,eq=saturation=1.3";;   # bright LED walls
  story) C="curves=all='0/0 0.12/0.11 0.35/0.42 0.65/0.77 1/1',vibrance=0.3,eq=saturation=1.04";;  # story episodes
  sun)   C="curves=all='0/0 0.2/0.14 0.5/0.47 0.75/0.78 1/1',vibrance=0.6,eq=saturation=1.6";;      # daylight
  city)  C="curves=all='0/0 0.2/0.13 0.5/0.46 0.75/0.76 1/0.97',vibrance=0.35,eq=saturation=1.32"; G=0.2;;  # rich daytime city: colour without neon
  xmas)  C="curves=all='0/0 0.2/0.17 0.45/0.5 0.7/0.79 1/1',vibrance=0.2,eq=saturation=1.06"; G=0.16;;  # Christmas night: clear and warm, colours stay true, no blue wash
  snow)  C="curves=all='0/0 0.2/0.12 0.5/0.44 0.75/0.74 0.9/0.91 1/1',vibrance=0.45,eq=saturation=1.2"; G=0.15;;  # snowy daylight: white snow keeps its shape
  warm)  C="colorbalance=rm=-0.07:bm=0.05:rh=-0.03:bh=0.03,curves=all='0/0 0.2/0.13 0.5/0.52 0.75/0.82 1/1',vibrance=0.3,eq=saturation=1.02"; G=0.2;;  # sunset and golden hour: contrast without orange skin
  *)     C="curves=all='0/0 0.12/0.12 0.35/0.45 0.65/0.8 1/1',vibrance=0.45,eq=saturation=1.18";;  # neon arena
esac
ffmpeg -y -loglevel error -i "$1" -filter_complex "[0]format=gbrp,$C,unsharp=5:5:0.7:5:5:0,format=gbrp,split[a][b];[b]scale=270:-1,curves=all='0/0 0.7/0 1/0.9',gblur=sigma=9,scale=1080:1920,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=$G,format=yuv420p" -c:v libx264 -preset veryfast -crf 12 "$2" </dev/null
