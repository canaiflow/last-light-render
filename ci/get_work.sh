if [ -n "${AUDIO_TAG:-}" ]; then
  curl -fsSL "https://github.com/$GITHUB_REPOSITORY/releases/download/$AUDIO_TAG/work.zip" -o /tmp/work.zip && unzip -qo /tmp/work.zip -d /content/work && echo "work restored from $AUDIO_TAG"
fi
