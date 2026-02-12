#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
OUT_DIR="$ROOT_DIR/Reels/Overlay_Pack_20260210"
LOGO_SCN4="$ROOT_DIR/Branding/Logos/logo icon.png"
LOGO_SCN5="$ROOT_DIR/Branding/Logos/Theme/text_logo.png"

mkdir -p "$OUT_DIR"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg is required but not found in PATH." >&2
  exit 1
fi

if [[ ! -f "$LOGO_SCN4" ]]; then
  echo "Logo file not found: $LOGO_SCN4" >&2
  exit 1
fi

if [[ ! -f "$LOGO_SCN5" ]]; then
  echo "Logo file not found: $LOGO_SCN5" >&2
  exit 1
fi

echo "Rendering overlay/transition MP4 pack to: $OUT_DIR"

# 33.0s @ 24fps => 792 frames
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -f lavfi -i "color=c=black@0.0:s=1080x1920:r=24,format=rgba" \
  -filter_complex "[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x161b22@0.50:t=fill,drawgrid=width=48:height=48:thickness=1:color=0xC62828@0.08:x='-mod(t*18,48)':y='-mod(t*18,48)'[base];[1:v]drawbox=x='-220+60*sin(2*PI*t/8)':y='140+40*cos(2*PI*t/9)':w=520:h=520:color=0xC62828@0.22:t=fill,drawbox=x='620+40*sin(2*PI*t/10)':y='1200+55*cos(2*PI*t/11)':w=420:h=420:color=0x1A4A7C@0.20:t=fill,drawbox=x='760+50*sin(2*PI*t/7)':y='-140+35*cos(2*PI*t/6)':w=360:h=360:color=0xC62828@0.16:t=fill,gblur=sigma=95:steps=2[orbs];[base][orbs]overlay=shortest=1,noise=alls=2:allf=t+u[out]" \
  -map "[out]" -frames:v 792 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 18 -movflags +faststart \
  "$OUT_DIR/OVL_GridOrbs_Loop_33s_1080x1920_24.mp4"

# 12 frames @ 24fps => 0.5s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -filter_complex "[0:v]drawgrid=width=44:height=44:thickness=1:color=0xC62828@0.12,drawbox=x=0:y='960+780*sin(12*t)-60':w=iw:h=120:color=0xC62828@0.55:t=fill,drawbox=x='540+520*sin(10*t)-170':y='960+700*cos(9*t)-13':w=340:h=26:color=white@0.08:t=fill,drawbox=x='540+500*cos(11*t)-130':y='960+720*sin(8*t)-7':w=260:h=14:color=0x1A4A7C@0.25:t=fill,noise=alls=35:allf=t+u,eq=contrast=1.45:brightness=0.02:saturation=0.35[out]" \
  -map "[out]" -frames:v 12 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 16 -movflags +faststart \
  "$OUT_DIR/TRN_RedGlitch_12f_24fps.mp4"

# 12 frames @ 24fps => 0.5s (variant B)
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -filter_complex "[0:v]drawgrid=width=40:height=40:thickness=1:color=0xC62828@0.14,drawbox=x='540+600*cos(11*t)-160':y='960+760*sin(10*t)-17':w=320:h=34:color=0xC62828@0.60:t=fill,drawbox=x='540+560*sin(13*t)-90':y='960+760*cos(8*t)-30':w=180:h=60:color=white@0.10:t=fill,drawbox=x=0:y=0:w=iw:h=ih:color=white@0.05:t=fill,noise=alls=28:allf=t+u,eq=contrast=1.55:brightness=0.01:saturation=0.40[out]" \
  -map "[out]" -frames:v 12 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 16 -movflags +faststart \
  "$OUT_DIR/TRN_RedGlitch_12f_24fps_B.mp4"

# 21 frames @ 24fps => 0.875s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -filter_complex "[0:v]drawgrid=width=48:height=48:thickness=1:color=0xC62828@0.08:x='-mod(t*24,48)':y='-mod(t*24,48)',drawbox=x='-240+(iw+480)*(t/0.833333)':y=0:w=240:h=ih:color=0xC62828@0.88:t=fill,drawbox=x='-120+(iw+240)*(t/0.833333)':y=0:w=90:h=ih:color=white@0.12:t=fill,noise=alls=8:allf=t+u[out]" \
  -map "[out]" -frames:v 21 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 17 -movflags +faststart \
  "$OUT_DIR/TRN_DigitalWipe_21f_24fps.mp4"

# 60 frames @ 24fps => 2.5s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -filter_complex "[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x161b22@0.45:t=fill,drawgrid=width=42:height=42:thickness=1:color=0xC62828@0.10,drawbox=x=140:y=600:w=800:h=720:color=0xC62828@0.10:t=fill,drawbox=x=140:y=600:w=800:h=3:color=0xC62828@0.70:t=fill,drawbox=x=140:y=1317:w=800:h=3:color=0xC62828@0.70:t=fill,drawbox=x=140:y=600:w=3:h=720:color=0xC62828@0.70:t=fill,drawbox=x=937:y=600:w=3:h=720:color=0xC62828@0.70:t=fill,drawbox=x=500:y=860:w=80:h=200:color=0xC62828@0.45:t=fill,drawbox=x=600:y=860:w=80:h=200:color=0xC62828@0.45:t=fill,drawbox=x=0:y='960+920*sin(6*t)-2':w=iw:h=4:color=white@0.05:t=fill,noise=alls=10:allf=t+u[out]" \
  -map "[out]" -frames:v 60 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 18 -movflags +faststart \
  "$OUT_DIR/SCN3_ErrorHold_60f_24fps.mp4"

# 168 frames @ 24fps => 7.0s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -f lavfi -i "color=c=black@0.0:s=1080x1920:r=24,format=rgba" \
  -loop 1 -framerate 24 -i "$LOGO_SCN4" \
  -filter_complex "[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x161b22@0.45:t=fill,drawgrid=width=50:height=50:thickness=1:color=0xC62828@0.07:x='-mod(t*12,50)':y='-mod(t*12,50)',drawbox=x=120:y=760:w=840:h=460:color=0x161b22@0.60:t=fill,drawbox=x=120:y=760:w=840:h=2:color=0xC62828@0.60:t=fill,drawbox=x=120:y=1218:w=840:h=2:color=0xC62828@0.60:t=fill[base];[1:v]drawbox=x='-180+50*sin(2*PI*t/10)':y='160+50*cos(2*PI*t/9)':w=430:h=430:color=0xC62828@0.18:t=fill,drawbox=x='700+40*sin(2*PI*t/11)':y='1220+45*cos(2*PI*t/8)':w=380:h=380:color=0x1A4A7C@0.16:t=fill,gblur=sigma=85:steps=2[orbs];[base][orbs]overlay=shortest=1[bg];[2:v]format=rgba,split=2[mark_g][mark_l];[mark_g]scale=760:-1,gblur=sigma=18:steps=2,colorchannelmixer=aa=0.28,fade=t=in:st=0:d=0.8:alpha=1,fade=t=out:st=6.2:d=0.8:alpha=1[glow];[bg][glow]overlay=x=(W-w)/2:y=500[pre];[mark_l]scale=560:-1,fade=t=in:st=0:d=0.8:alpha=1,fade=t=out:st=6.2:d=0.8:alpha=1[logo];[pre][logo]overlay=x=(W-w)/2:y=600,noise=alls=3:allf=t+u[out]" \
  -map "[out]" -frames:v 168 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 18 -movflags +faststart \
  "$OUT_DIR/SCN4_ResolutionFrame_168f_24fps.mp4"

# 120 frames @ 24fps => 5.0s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -f lavfi -i "color=c=black@0.0:s=1080x1920:r=24,format=rgba" \
  -loop 1 -framerate 24 -i "$LOGO_SCN5" \
  -filter_complex "[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0x161b22@0.45:t=fill,drawgrid=width=50:height=50:thickness=1:color=0xC62828@0.08:x='-mod(t*15,50)':y='-mod(t*15,50)'[base];[1:v]drawbox=x='-200+55*sin(2*PI*t/8)':y='220+45*cos(2*PI*t/7)':w=500:h=500:color=0xC62828@0.20:t=fill,drawbox=x='760+40*sin(2*PI*t/10)':y='1120+40*cos(2*PI*t/9)':w=360:h=360:color=0x1A4A7C@0.17:t=fill,gblur=sigma=90:steps=2[orbs];[base][orbs]overlay=shortest=1[tmp];[2:v]format=rgba,colorkey=0x0a0a0a:0.35:0.10,split=2[text_g][text_l];[text_g]scale=1020:-1,gblur=sigma=18:steps=2,colorchannelmixer=aa=0.22,fade=t=in:st=0:d=0.6:alpha=1,fade=t=out:st=4.2:d=0.8:alpha=1[glow];[tmp][glow]overlay=x=(W-w)/2:y=(H-h)/2[pre];[text_l]scale=820:-1,fade=t=in:st=0:d=0.6:alpha=1,fade=t=out:st=4.2:d=0.8:alpha=1[logo];[pre][logo]overlay=x=(W-w)/2:y=(H-h)/2,noise=alls=2:allf=t+u[out]" \
  -map "[out]" -frames:v 120 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 17 -movflags +faststart \
  "$OUT_DIR/SCN5_EndCard_120f_24fps.mp4"

# 12 frames @ 24fps => 0.5s
ffmpeg -y \
  -f lavfi -i "color=c=#0d1117:s=1080x1920:r=24" \
  -filter_complex "[0:v]drawgrid=width=50:height=50:thickness=1:color=0xC62828@0.08,fade=t=out:st=0:d=0.5[out]" \
  -map "[out]" -frames:v 12 -r 24 -pix_fmt yuv420p -c:v libx264 -preset medium -crf 18 -movflags +faststart \
  "$OUT_DIR/OUT_Fade_12f_24fps.mp4"

echo "Done."
