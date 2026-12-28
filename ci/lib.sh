W="${GITHUB_WORKSPACE:-$PWD}"
cd "$W"
eval "$(python3 "$W/ci/env.py")"
export TAG="r-$ID"
up() {
  local a=()
  for f in "$@"; do [ -f "$f" ] && a+=("$f"); done
  if [ ${#a[@]} -gt 0 ]; then gh release upload "$TAG" "${a[@]}" --clobber -R "$GITHUB_REPOSITORY" >/dev/null 2>&1 || echo "upload failed"; fi
}
