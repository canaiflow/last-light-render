W="${GITHUB_WORKSPACE:-$PWD}"
sudo mkdir -p /content && sudo chown "$USER" /content
mkdir -p /content/work /content/out/deliver /content/assets
rm -rf /content/proj && cp -r "$W/proj" /content/proj
sudo apt-get -qq update >/dev/null 2>&1
sudo DEBIAN_FRONTEND=noninteractive apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 libglu1-mesa xz-utils ffmpeg espeak-ng libsndfile1 zip unzip >/dev/null 2>&1
python3 -m pip install -q numpy pillow scipy uv
echo "prep done: $(python3 --version) uv=$(command -v uv) ffmpeg=$(command -v ffmpeg) nproc=$(nproc)"
