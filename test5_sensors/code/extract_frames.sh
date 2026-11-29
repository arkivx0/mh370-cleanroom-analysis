#!/bin/sh
# Contact sheets / stills used in test5_sensors/README.md (run from repo root)
D=footage/ny_h265-lossless-uav-capture-regicide-anon.mp4; S=footage/gd_sat_5Ok1A1fSzxY.mp4; O=test5_sensors/frames
for t in 2 20 60 100 130; do ffmpeg -v error -y -ss $t -i $D -frames:v 1 -vf scale=1024:-2 $O/drone_t$t.png; done
for t in 5 40 68 90 120; do ffmpeg -v error -y -ss $t -i $S -frames:v 1 -vf scale=1024:-2 $O/sat_t$t.png; done
ffmpeg -v error -y -i $D -vf "crop=960:720:160:0,fps=1/6,scale=320:240,tile=6x4" -frames:v 1 $O/drone_contact.png
ffmpeg -v error -y -ss 120 -t 12 -i $D -vf "crop=960:720:160:0,fps=2,scale=240:180,tile=6x4" -frames:v 1 $O/drone_flash_sheet.png
