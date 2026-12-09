set -e
cd /home/claude/sleep
python3 vis.py rain loops/rain.mp4 && echo VIS rain
python3 vis.py brown loops/brown.mp4 && echo VIS brown
python3 vis.py sky loops/sky.mp4 && echo VIS sky
python3 musicbox.py brahms 12 aud/brahms12.m4a && echo AUD brahms
python3 musicbox.py twinkle 12 aud/twinkle12.m4a && echo AUD twinkle
python3 audio.py rain 10800 aud/rain3h.m4a && echo AUD rain
python3 audio.py brown 10800 aud/brown3h.m4a && echo AUD brown
mk(){ # loop secs audio out audio_loops volume
  n=$(python3 -c "import math;print(math.ceil($2/$( ffprobe -v error -show_entries format=duration -of csv=p=0 $1))+1)")
  rm -f /tmp/l.txt; for i in $(seq $n); do echo "file '$PWD/$1'" >> /tmp/l.txt; done
  ffmpeg -v error -y -f concat -safe 0 -i /tmp/l.txt -stream_loop $5 -i $3 -map 0:v -map 1:a -c:v copy -af "volume=$6" -c:a aac -b:a 160k -t $2 -movflags +faststart $4.tmp.mp4 && mv $4.tmp.mp4 $4
  echo FINAL $4
}
mk loops/rain.mp4 10800 aud/rain3h.m4a out/sns1-rain-library-3h.mp4 0 1.0
mk loops/brown.mp4 10800 aud/brown3h.m4a out/sns2-brown-noise-3h.mp4 0 1.0
mk loops/sky.mp4 3600 aud/brahms12.m4a out/lml1-brahms-1h.mp4 5 0.7
mk loops/sky.mp4 3600 aud/twinkle12.m4a out/lml2-twinkle-1h.mp4 5 0.7
echo ALLDONE
