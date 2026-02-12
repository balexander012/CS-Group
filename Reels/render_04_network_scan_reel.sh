#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_FILE="$ROOT_DIR/04_CSGroup_Network_Scan_Reel.mp4"
GLITCH_FILE="$ROOT_DIR/Overlay_Pack_20260210/TRN_RedGlitch_12f_24fps.mp4"
OVERLAY_DIR="$ROOT_DIR/overlay_text_network_scan"
PY_PIL_PATH="/tmp/pillow_test"

if [[ ! -f "$GLITCH_FILE" ]]; then
  echo "Missing glitch asset: $GLITCH_FILE" >&2
  exit 1
fi

if [[ ! -d "$PY_PIL_PATH" ]]; then
  echo "Missing Pillow install at $PY_PIL_PATH" >&2
  exit 1
fi

PYTHONPATH="$PY_PIL_PATH" python3 "$ROOT_DIR/generate_network_scan_overlays.py"

FILTER_FILE="$(mktemp /tmp/csgroup_network_scan_filter_png.XXXXXX)"
trap 'rm -f "$FILTER_FILE"' EXIT

cat > "$FILTER_FILE" <<EOF
[0:v]format=rgba,
drawbox=x=0:y=0:w=iw:h=ih:color=0x05070d@1.0:t=fill,
drawgrid=width=60:height=60:thickness=1:color=0x1e7fff@0.13:x='-mod(t*30,60)':y='-mod(t*18,60)',
drawbox=x=0:y='h*0.25+200*sin(2*PI*t/7)':w=iw:h=2:color=0x2f9bff@0.12:t=fill,
drawbox=x='w*0.2+170*sin(2*PI*t/11)':y=0:w=2:h=ih:color=0x2f9bff@0.10:t=fill,
noise=alls=3:allf=t+u,
eq=contrast=1.15:brightness=-0.03:saturation=0.72
[bg];

[1:v]fps=30,scale=1080:1920,format=rgba,colorchannelmixer=rr=1:gg=0.3:bb=0.3:aa=0.45[glitch];
[bg][glitch]overlay=shortest=1:enable='between(t,0.05,0.15)+between(t,8.0,8.12)'[v0];

[v0]
drawbox=x='w/2+130':y=975:w='if(lt(t,1.02),0,if(lt(t,1.26),(t-1.02)*1350,325))':h=12:color=0xff2b2b@0.95:t=fill:enable='between(t,0.8,2.2)',
drawbox=x=95:y=1090:w=165:h=165:color=0x2f9bff@0.25:t=fill:enable='between(t,2.45,4.0)',
drawbox=x=95:y=1090:w=165:h=165:color=0x2f9bff@0.95:t=4:enable='between(t,2.45,4.0)',
drawbox=x=300:y=1090:w=165:h=165:color=0x2f9bff@0.25:t=fill:enable='between(t,2.62,4.0)',
drawbox=x=300:y=1090:w=165:h=165:color=0x2f9bff@0.95:t=4:enable='between(t,2.62,4.0)',
drawbox=x=505:y=1090:w=165:h=165:color=0x2f9bff@0.25:t=fill:enable='between(t,2.79,4.0)',
drawbox=x=505:y=1090:w=165:h=165:color=0x2f9bff@0.95:t=4:enable='between(t,2.79,4.0)',
drawbox=x=710:y=1090:w=165:h=165:color=0x2f9bff@0.25:t=fill:enable='between(t,2.96,4.0)',
drawbox=x=710:y=1090:w=165:h=165:color=0x2f9bff@0.95:t=4:enable='between(t,2.96,4.0)',
drawbox=x=915:y=1090:w=165:h=165:color=0x2f9bff@0.20:t=fill:enable='between(t,3.15,4.0)',
drawbox=x=915:y=1090:w=165:h=165:color=0x2f9bff@0.95:t=4:enable='between(t,3.15,4.0)',
drawbox=x=915:y=1090:w=165:h=165:color=0xff2b2b@0.30:t=fill:enable='between(t,4.0,6.0)',
drawbox=x=915:y=1090:w=165:h=165:color=0xff2b2b@0.98:t=5:enable='between(t,4.0,6.0)',
drawbox=x=440:y=1060:w=200:h=200:color=0x2f9bff@0.25:t=fill:enable='between(t,6.30,6.58)',
drawbox=x=440:y=1060:w=200:h=200:color=0x2f9bff@0.95:t=4:enable='between(t,6.30,6.58)',
drawbox=x='if(between(t,6.78,7.08),-220+((t-6.78)/0.30)*(w+440),-500)':y=0:w=220:h=ih:color=white@0.20:t=fill:enable='between(t,6.78,7.08)',
drawbox=x=120:y=760:w=840:h=360:color=0x2f9bff@0.95:t=4:enable='between(t,10.5,13.0)',
drawbox=x=90:y=700:w=900:h=500:color=0x2f9bff@0.95:t=4:enable='between(t,13.0,15.0)',
drawbox=x=90:y=700:w=900:h=500:color=0x2f9bff@0.80:t=8:enable='between(t,13.0,15.0)*lt(mod(t-13,0.70),0.28)',
drawbox=x=815:y=1140:w=145:h=95:color=0x2f9bff@0.28:t=fill:enable='between(t,13.34,14.10)',
drawbox=x=815:y=1140:w=145:h=95:color=0x2f9bff@0.95:t=4:enable='between(t,13.34,14.10)',
drawbox=x=860:y=1228:w=26:h=26:color=0x2f9bff@0.95:t=fill:enable='between(t,13.34,14.10)',
drawbox=x=0:y=0:w=iw:h=ih:color=0x08121e@0.20:t=fill:enable='between(t,10.5,15.0)'
[v1];

[v1][2:v]overlay=enable='between(t,0,0.8)'[v2];
[v2][3:v]overlay=enable='between(t,0.8,2.2)'[v3];
[v3][4:v]overlay=enable='between(t,2.2,4.0)'[v4];
[v4][5:v]overlay=enable='between(t,4.0,6.0)'[v5];
[v5][6:v]overlay=enable='between(t,6.0,8.0)'[v6];
[v6][7:v]overlay=enable='between(t,8.0,10.5)'[v7];
[v7][8:v]overlay=enable='between(t,10.5,13.0)'[v8];
[v8][9:v]overlay=enable='between(t,13.0,15.0)'[v9];
[v9][10:v]overlay=enable='between(t,13.0,15.0)'[v10];
[v10][11:v]overlay=enable='between(t,8.0,10.5)'[v11];
[v11][12:v]overlay=enable='between(t,2.45,4.0)'[v12];
[v12][13:v]overlay=enable='between(t,2.62,4.0)'[v13];
[v13][14:v]overlay=enable='between(t,2.79,4.0)'[v14];
[v14][15:v]overlay=enable='between(t,2.96,4.0)'[v15];
[v15][16:v]overlay=enable='between(t,3.15,4.0)*lt(mod(t,0.35),0.18)'[v16];
[v16][17:v]overlay=enable='between(t,4.0,6.0)*lt(mod(t,0.28),0.16)'[v17];
[v17][18:v]overlay=enable='between(t,6.30,6.58)'[v18];
[v18][19:v]overlay=enable='between(t,13.34,14.10)'[v19];

[v19]scale=w='1080*(1+0.05*between(t,4,6))':h='1920*(1+0.05*between(t,4,6))':eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)/2,format=yuv420p[vout];

[20:a]atrim=0:15,asetpts=PTS-STARTPTS[bed];
[21:a]adelay=1750|1750,volume=0.30[beep];
[22:a]adelay=8000|8000,volume=0.90,afade=t=out:st=8.20:d=0.22[bass];
[bed][beep][bass]amix=inputs=3:normalize=0,volume='if(between(t,12.8,13.0),0.08,1)',alimiter=limit=0.92[aout]
EOF

ffmpeg -y \
  -f lavfi -i "color=c=#06090f:s=1080x1920:r=30:d=15" \
  -stream_loop -1 -i "$GLITCH_FILE" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/01_hook.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/02_miss_this.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/03_question_devices.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/04_which_one.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/05_admin_access.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/06_fail_question.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/07_find_15_min.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/08_cta_title.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/09_cta_comment.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/10_warning_triangle.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/11_phone_label.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/12_laptop_label.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/13_printer_label.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/14_camera_label.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/15_unknown_white.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/16_unknown_red.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/17_key_label.png" \
  -loop 1 -t 15 -i "$OVERLAY_DIR/18_bubble_dots.png" \
  -f lavfi -i "aevalsrc=exprs='0.11*sin(2*PI*54*t)*(0.64+0.36*sin(2*PI*2.2*t))+0.03*sin(2*PI*180*t)*if(lt(mod(t\\,0.5)\\,0.08)\\,1\\,0)':s=48000:d=15" \
  -f lavfi -i "sine=f=1600:r=48000:d=0.10" \
  -f lavfi -i "sine=f=48:r=48000:d=0.42" \
  -filter_complex_script "$FILTER_FILE" \
  -map "[vout]" \
  -map "[aout]" \
  -r 30 \
  -c:v libx264 \
  -preset medium \
  -crf 18 \
  -pix_fmt yuv420p \
  -c:a aac \
  -b:a 192k \
  -ar 48000 \
  -movflags +faststart \
  -t 15 \
  "$OUT_FILE"

echo "Rendered: $OUT_FILE"
