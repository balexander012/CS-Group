#!/usr/bin/env bash
#
# CS Group Network Scan Reel – Render v2
# Dramatically improved: animated grid, glow bg, proper scene timing, better audio
#
set -euo pipefail

FFMPEG="/usr/local/bin/ffmpeg"
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
OUT_FILE="$ROOT_DIR/04_CSGroup_Network_Scan_Reel.mp4"
OVL="$ROOT_DIR/overlay_text_network_scan_v2"

# Check deps
if [[ ! -x "$FFMPEG" ]]; then
  echo "ERROR: ffmpeg not found at $FFMPEG" >&2
  exit 1
fi

# Regenerate overlays
echo "==> Generating overlays..."
cd "$ROOT_DIR"
python3 generate_network_scan_overlays_v2.py

# Verify overlays exist
for f in 01_hook.png 02_miss_this.png 02b_red_underline.png \
         03_question_devices.png 03b_device_icons.png 03b_device_icons_unknown.png \
         04_which_one.png 04b_unknown_red.png \
         05_admin_access.png \
         06_80_percent.png 06b_warning_triangle.png \
         07_find_15_min.png \
         08_cta.png \
         fx_glitch_light.png fx_glitch_heavy.png fx_scan_sweep.png; do
  if [[ ! -f "$OVL/$f" ]]; then
    echo "ERROR: Missing overlay $OVL/$f" >&2
    exit 1
  fi
done

echo "==> Building video..."

FILTER_FILE="$(mktemp /tmp/csgroup_v2_filter.XXXXXX)"
trap 'rm -f "$FILTER_FILE"' EXIT

# ─────────────────────────────────────────────────────────────
# FILTER COMPLEX
# ─────────────────────────────────────────────────────────────
# Input mapping:
# [0:v] = base color (dark bg)
# [1:v]-[14:v] = overlay PNGs (01_hook through fx_scan_sweep)
# [15:a] = synth bass bed
# [16:a] = error beep
# [17:a] = bass hit
# [18:a] = sub rumble
# ─────────────────────────────────────────────────────────────

cat > "$FILTER_FILE" << FILTEREOF
[0:v]format=rgba,

drawgrid=width=80:height=80:thickness=1:color=0x1a6fd4@0.08:x='-mod(t*25,80)':y='-mod(t*15,80)',

drawbox=x=0:y='h*0.15+150*sin(2*PI*t/8)':w=iw:h=1:color=0x2f9bff@0.06:t=fill,
drawbox=x=0:y='h*0.45+180*sin(2*PI*t/11+1)':w=iw:h=1:color=0x2f9bff@0.05:t=fill,
drawbox=x=0:y='h*0.75+120*sin(2*PI*t/6+2)':w=iw:h=1:color=0x2f9bff@0.04:t=fill,

drawbox=x='w*0.20+100*sin(2*PI*t/9)':y=0:w=1:h=ih:color=0x2f9bff@0.05:t=fill,
drawbox=x='w*0.50+130*sin(2*PI*t/13+1)':y=0:w=1:h=ih:color=0x2f9bff@0.04:t=fill,
drawbox=x='w*0.80+90*sin(2*PI*t/7+2)':y=0:w=1:h=ih:color=0x2f9bff@0.05:t=fill,

noise=alls=2:allf=t+u,

eq=contrast=1.12:brightness=-0.02:saturation=0.65
[bg];

[bg][1:v]overlay=enable='between(t,0,0.8)':format=auto[s01];

[s01][2:v]overlay=enable='between(t,0.8,2.2)':format=auto[s02a];
[s02a][3:v]overlay=enable='between(t,1.02,2.2)':format=auto[s02];

[s02][4:v]overlay=enable='between(t,2.2,4.0)':format=auto[s03a];
[s03a][5:v]overlay=enable='between(t,2.4,3.1)':format=auto[s03b];
[s03b][6:v]overlay=enable='between(t,3.1,4.0)':format=auto[s03];

[s03][7:v]overlay=enable='between(t,4.0,6.0)':format=auto[s04a];
[s04a][8:v]overlay=enable='between(t,4.0,6.0)':format=auto[s04];

[s04][9:v]overlay=enable='between(t,6.0,8.0)':format=auto[s05];

[s05][10:v]overlay=enable='between(t,8.0,10.5)':format=auto[s06a];
[s06a][11:v]overlay=enable='between(t,8.12,10.5)':format=auto[s06];

[s06][12:v]overlay=enable='between(t,10.5,13.0)':format=auto[s07];

[s07][13:v]overlay=enable='between(t,13.0,15.0)':format=auto[s08];

[s08][14:v]overlay=enable='between(t,0.02,0.14)+between(t,8.0,8.10)':format=auto[s_glitch];
[s_glitch][15:v]overlay=enable='between(t,6.78,7.08)':format=auto[vfx];

[vfx]
scale=w='1080*(1+0.04*between(t,4,6)*((t-4)/2))':h='1920*(1+0.04*between(t,4,6)*((t-4)/2))':eval=frame,
crop=1080:1920:(iw-1080)/2:(ih-1920)/2,

drawbox=x=0:y=0:w=iw:h=ih:color=white@0.30:t=fill:enable='between(t,0.05,0.10)',
drawbox=x=0:y=0:w=iw:h=ih:color=0xff3232@0.18:t=fill:enable='between(t,8.0,8.08)',

format=yuv420p
[vout];

[16:a]atrim=0:15,asetpts=PTS-STARTPTS,volume=0.65[bed];

[17:a]adelay=1100|1100,volume=0.20[beep];

[18:a]adelay=8000|8000,volume=0.75,afade=t=out:st=8.30:d=0.30[bass];

[19:a]volume=0.15[rumble];

[bed][beep][bass][rumble]amix=inputs=4:normalize=0,
volume='if(between(t,12.8,13.0),0.12,1)',
highpass=f=30,
alimiter=limit=0.90
[aout]
FILTEREOF

# ─────────────────────────────────────────────────────────────
# FFMPEG COMMAND
# ─────────────────────────────────────────────────────────────
"$FFMPEG" -y \
  -f lavfi -i "color=c=#060a14:s=1080x1920:r=30:d=15" \
  \
  -loop 1 -t 15 -i "$OVL/01_hook.png" \
  -loop 1 -t 15 -i "$OVL/02_miss_this.png" \
  -loop 1 -t 15 -i "$OVL/02b_red_underline.png" \
  -loop 1 -t 15 -i "$OVL/03_question_devices.png" \
  -loop 1 -t 15 -i "$OVL/03b_device_icons.png" \
  -loop 1 -t 15 -i "$OVL/03b_device_icons_unknown.png" \
  -loop 1 -t 15 -i "$OVL/04_which_one.png" \
  -loop 1 -t 15 -i "$OVL/04b_unknown_red.png" \
  -loop 1 -t 15 -i "$OVL/05_admin_access.png" \
  -loop 1 -t 15 -i "$OVL/06_80_percent.png" \
  -loop 1 -t 15 -i "$OVL/06b_warning_triangle.png" \
  -loop 1 -t 15 -i "$OVL/07_find_15_min.png" \
  -loop 1 -t 15 -i "$OVL/08_cta.png" \
  -loop 1 -t 15 -i "$OVL/fx_glitch_heavy.png" \
  -loop 1 -t 15 -i "$OVL/fx_scan_sweep.png" \
  \
  -f lavfi -i "aevalsrc=exprs='0.08*sin(2*PI*50*t)*(0.6+0.4*sin(2*PI*1.8*t))+0.04*sin(2*PI*100*t)*(0.5+0.5*sin(2*PI*3.5*t))+0.02*sin(2*PI*200*t)*if(lt(mod(t\,0.5)\,0.06)\,1\,0)+0.015*sin(2*PI*150*t)*sin(2*PI*0.3*t)':s=48000:d=15" \
  -f lavfi -i "sine=f=1800:r=48000:d=0.08" \
  -f lavfi -i "aevalsrc=exprs='0.7*sin(2*PI*42*t)*exp(-3*t)+0.3*sin(2*PI*84*t)*exp(-5*t)':s=48000:d=0.50" \
  -f lavfi -i "aevalsrc=exprs='0.04*sin(2*PI*32*t)*(0.7+0.3*sin(2*PI*0.5*t))':s=48000:d=15" \
  \
  -filter_complex_script "$FILTER_FILE" \
  -map "[vout]" \
  -map "[aout]" \
  -r 30 \
  -c:v libx264 \
  -preset medium \
  -crf 17 \
  -pix_fmt yuv420p \
  -c:a aac \
  -b:a 192k \
  -ar 48000 \
  -movflags +faststart \
  -t 15 \
  "$OUT_FILE"

echo ""
echo "==> Rendered: $OUT_FILE"
echo "    Resolution: 1080x1920 | Duration: 15s | FPS: 30"
