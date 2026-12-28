source "$GITHUB_WORKSPACE/ci/lib.sh"
bash "$W/ci/prep.sh" > /tmp/prep.log 2>&1
STAGES=setup python3 /content/proj/run2.py > /tmp/setup.log 2>&1
bash "$W/ci/get_work.sh"
t0=$(date +%s)
STAGES=assets,final ONLY="$SHOT" RW="$RW" RH="$RH" SPP="$SPP" python3 /content/proj/run2.py 2>&1 | tee /tmp/final_$SHOT.log
echo "secs $(( $(date +%s) - t0 )) frames $(ls /content/out/final/$SHOT 2>/dev/null | wc -l)" >> /tmp/final_$SHOT.log
up /tmp/final_$SHOT.log
