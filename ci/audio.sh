source "$GITHUB_WORKSPACE/ci/lib.sh"
bash "$W/ci/prep.sh" > /tmp/prep.log 2>&1
cd /content
STAGES=assets,tts,audio python3 /content/proj/run2.py 2>&1 | tee /tmp/audio.log
rc=${PIPESTATUS[0]}
(cd /content/work && zip -qr /tmp/work.zip .)
M=$(find /content -name 'mix*.wav' 2>/dev/null | head -1)
up /tmp/work.zip /tmp/audio.log /tmp/prep.log "$M"
echo "exit=$rc" > /tmp/DONE_audio.txt
up /tmp/DONE_audio.txt
