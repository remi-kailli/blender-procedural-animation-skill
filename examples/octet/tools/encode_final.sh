#!/bin/bash
# Final montage (docs/FINAL_EDIT_PLAN.md): seq1 f13-64 | seq2 f5-85 | seq3 f3-92 | seq4 f3-144 = 365 frames (15.208 s)
# voices: 0.750 / 2.333 / 5.833 / 9.500 s (lip sync kept: (VS - in) / 24 after each sequence's start)
cd "$(dirname "$0")/.."; mkdir -p output build/film; rm -f build/film/*.png
n=0
add() { for i in $(seq $2 $3); do n=$((n + 1)); cp "$1/f_$(printf %04d $i).png" "build/film/f_$(printf %04d $n).png"; done; }
add renders/post 13 64; add renders/post_s2 5 85; add renders/post_s3 3 92; add renders/post_s4 3 144
D=$(python3 -c "print(round($n/24, 3))" 2>/dev/null || echo 15.208)
echo "frames $n duration $D"
ENC="-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 48000 -movflags +faststart"
ffmpeg -y -loglevel error -framerate 24 -i build/film/f_%04d.png -i audio/voice.wav -i audio/voice2.wav -i audio/voice3.wav -i audio/voice4.wav \
  -filter_complex "[1:a]adelay=750|750[a1];[2:a]adelay=2333|2333[a2];[3:a]adelay=5833|5833[a3];[4:a]adelay=9500|9500[a4];[a1][a2][a3][a4]amix=inputs=4:normalize=0,apad=whole_dur=$D[a]" \
  -map 0:v -map "[a]" -t $D $ENC output/Octet_film_final.mp4
ffmpeg -y -loglevel error -i output/Octet_film_final.mp4 -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -movflags +faststart output/Octet_film_final_web.mp4
for f in output/Octet_film_final.mp4 output/Octet_film_final_web.mp4; do ffprobe -v error -show_entries format=duration,size -of csv=p=0 $f; done
rm -rf build/film
