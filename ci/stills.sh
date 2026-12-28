source "$GITHUB_WORKSPACE/ci/lib.sh"
bash "$W/ci/prep.sh" > /tmp/prep.log 2>&1
STAGES=setup python3 /content/proj/run2.py > /tmp/setup.log 2>&1
/content/blender/blender --version 2>&1 | head -2 >> /tmp/setup.log
bash "$W/ci/get_work.sh"
if [ -z "$AUDIO_TAG" ]; then STAGES=assets,audio python3 /content/proj/run2.py > /tmp/audio_est.log 2>&1; fi
STAGES=assets,stills python3 /content/proj/run2.py 2>&1 | tee /tmp/stills.log
(cd /content/out && zip -qr /tmp/stills.zip stills)
up /content/out/deliver/animatic_stills.jpg /tmp/stills.zip /tmp/stills.log /tmp/setup.log /tmp/prep.log /tmp/audio_est.log
if [ "$BENCH" = "1" ]; then
  : > /tmp/bench.txt
  for s in S05 S11 S19; do for spp in 16 32; do
    t0=$(date +%s%N)
    /content/blender/blender -b --factory-startup -noaudio -P /content/proj/job_shot.py -- shot=$s out=/tmp/bench w=1080 h=1920 spp=$spp mode=still frac=0.55 > /tmp/bench_$s.log 2>&1
    t1=$(date +%s%N)
    echo "$s spp=$spp $(( (t1 - t0) / 1000000 )) ms" >> /tmp/bench.txt
  done; done
  echo "nproc=$(nproc)" >> /tmp/bench.txt
  up /tmp/bench.txt /tmp/bench/S05.png /tmp/bench_S05.log
fi
echo done > /tmp/DONE_stills.txt
up /tmp/DONE_stills.txt
