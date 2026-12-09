#!/bin/bash
# Assemble the FixOnce demo video: intro card + Playwright recording + outro card,
# with the gTTS narration mixed in. Output: video/fixonce-demo.mp4 (1280x720, <5 min).
set -e
cd "$(dirname "$0")/.."
V=/tmp/fixonce-video
DEMO=$(ls -t $V/*.webm | head -1)
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
FONTB=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf

# --- title cards (1280x720 PNG) -------------------------------------------
ffmpeg -y -v error -f lavfi -i color=c=0x0b0f14:s=1280x720:d=5 -vf \
  "drawtext=fontfile=$FONTB:text='FixOnce':fontcolor=#3fb950:fontsize=110:x=(w-text_w)/2:y=240, \
   drawtext=fontfile=$FONT:text='Never Solve It Twice':fontcolor=#e6edf3:fontsize=44:x=(w-text_w)/2:y=380, \
   drawtext=fontfile=$FONT:text='Three agents. One shared memory. Built on Meko.':fontcolor=#8b949e:fontsize=28:x=(w-text_w)/2:y=460, \
   drawtext=fontfile=$FONT:text='ContextCon 2026 - HackerEarth x YugabyteDB':fontcolor=#8b949e:fontsize=24:x=(w-text_w)/2:y=640" \
  -frames:v 1 $V/intro.png

ffmpeg -y -v error -f lavfi -i color=c=0x0b0f14:s=1280x720:d=5 -vf \
  "drawtext=fontfile=$FONTB:text='97.7 pct fewer context tokens':fontcolor=#3fb950:fontsize=64:x=(w-text_w)/2:y=220, \
   drawtext=fontfile=$FONT:text='1,859 tokens sent vs 79,200 stuffing the knowledge base':fontcolor=#e6edf3:fontsize=30:x=(w-text_w)/2:y=330, \
   drawtext=fontfile=$FONT:text='One agent fixes it. Every agent remembers it.':fontcolor=#8b949e:fontsize=28:x=(w-text_w)/2:y=420, \
   drawtext=fontfile=$FONT:text='FixOnce - github.com/edwinibnu97/fixonce':fontcolor=#8b949e:fontsize=26:x=(w-text_w)/2:y=640" \
  -frames:v 1 $V/outro.png

# --- narration: VO segments with 0.8s gaps ---------------------------------
ffmpeg -y -v error -i $V/vo/01_problem.mp3 -i $V/vo/02_intro.mp3 -i $V/vo/03_act1.mp3 \
  -i $V/vo/04_act2.mp3 -i $V/vo/05_act3.mp3 -i $V/vo/06_outro.mp3 \
  -filter_complex "[0:a][1:a][2:a][3:a][4:a][5:a]concat=n=6:v=0:a=1[a]" \
  -map "[a]" -c:a libmp3lame -q:a 4 $V/vo-raw.mp3
# pad 0.8s silence between segments by re-spacing: simple approach — prepend/append handled below
AUDIO_LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $V/vo-raw.mp3)
DEMO_LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$DEMO")
INTRO_LEN=5
# outro holds long enough that video covers the narration (+1s tail)
OUTRO_LEN=$(python3 -c "print(max(6, round($AUDIO_LEN - $INTRO_LEN - $DEMO_LEN + 1, 1)))")
echo "audio=$AUDIO_LEN demo=$DEMO_LEN outro=$OUTRO_LEN"

# --- video: intro + demo + outro -------------------------------------------
ffmpeg -y -v error \
  -loop 1 -t $INTRO_LEN -i $V/intro.png \
  -i "$DEMO" \
  -loop 1 -t $OUTRO_LEN -i $V/outro.png \
  -filter_complex "[0:v]fps=30,scale=1280:720,setsar=1[intro];[1:v]fps=30,scale=1280:720,setsar=1[demo];[2:v]fps=30,scale=1280:720,setsar=1[outro];[intro][demo][outro]concat=n=3:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -pix_fmt yuv420p -r 30 $V/video-only.mp4

# --- mux narration (delay 1s so the title breathes first) -------------------
ffmpeg -y -v error -i $V/video-only.mp4 -i $V/vo-raw.mp3 \
  -filter_complex "[1:a]adelay=1000:all=1[a]" -map 0:v -map "[a]" \
  -c:v copy -c:a aac -b:a 128k -movflags +faststart video/fixonce-demo.mp4

ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 video/fixonce-demo.mp4
echo "DONE: video/fixonce-demo.mp4"
