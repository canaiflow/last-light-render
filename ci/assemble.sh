source "$GITHUB_WORKSPACE/ci/lib.sh"
bash "$W/ci/prep.sh" > /tmp/prep.log 2>&1
bash "$W/ci/get_work.sh"
cd /content/out/final
for d in frames-*; do mv "$d" "${d#frames-}"; done
ls /content/out/final | tr '\n' ' '
cd /content
STAGES=assets,asm_final python3 /content/proj/run2.py 2>&1 | tee /tmp/assemble.log
up /content/out/deliver/the_last_light.mp4 /tmp/assemble.log
echo "done" > /tmp/DONE_assemble.txt
up /tmp/DONE_assemble.txt
