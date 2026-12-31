#!/bin/bash
# Made by Seif Hashish.
# deliver.sh out/full/film.mov <name> [folder] : the files that go out, made from the finished film.
#   <name>.mov and <name>.mp4   the same pictures and sound, only the wrapping differs: nothing is encoded again
#                               WAV=sound/film.wav puts the uncompressed sound into the MOV: the one to upload, a site presses the sound again
#   <name>-phone.mp4            720p and under 30 MB, for messages and a quick look on a phone
# A name that is taken is never written over. The MOV is made by ffmpeg's own MOV writer: one that was only renamed plays without sound on some phones.
set -euo pipefail
F="$1"; D="${3:-.}"; B="$D/$2"; mkdir -p "$D"
for x in "$B.mov" "$B.mp4" "$B-phone.mp4"; do [ -e "$x" ] && { echo "$x is there already: choose another name"; exit 1; }; done
if [ -n "${WAV:-}" ]; then
  python3 - "$F" "$WAV" <<'PY' || exit 1
import subprocess, sys
a, b = (float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0) for f in sys.argv[1:3])
abs(a - b) > .1 and sys.exit(f'the sound is {b:.2f} s and the film {a:.2f} s: not the sound of this film')
PY
  ffmpeg -nostdin -v error -i "$F" -i "$WAV" -map 0:v:0 -map 1:a:0 -c:v copy -c:a pcm_s16le -movflags +faststart -f mov "$B.mov"
else ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' -c copy -movflags +faststart -f mov "$B.mov"; fi
 ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' -c copy -movflags +faststart -f mp4 "$B.mp4"
T="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F")"; R="$(python3 -c "print(int(min(6000, 27.5 * 8000 / float('$T') - 160)))")"; P="$(mktemp -d)"; trap 'rm -rf "$P"' EXIT
O=(-vf "scale=720:720:force_original_aspect_ratio=increase:force_divisible_by=2:flags=lanczos" -c:v libx264 -preset medium -b:v "${R}k" -maxrate "$((R * 2))k" -bufsize "$((R * 3))k" -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -passlogfile "$P/pass")
ffmpeg -nostdin -v error -y -i "$F" "${O[@]}" -pass 1 -an -f null /dev/null; ffmpeg -nostdin -v error -i "$F" -map 0:v:0 -map '0:a:0?' "${O[@]}" -pass 2 -c:a aac -b:a 160k -movflags +faststart "$B-phone.mp4"
ls -lh "$B.mov" "$B.mp4" "$B-phone.mp4" | awk '{print $5, $NF}'
