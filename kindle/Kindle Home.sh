#!/bin/sh
# Name: Kindle Home
# Author: Pech
# Turns on the homepage sleep screen + the 30-minute refresh.
# Tap once after every restart. Tapping again is harmless.
DIR=/mnt/us/kindle-home
LOG=$DIR/log.txt
SS=$DIR/ss
log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG"; sync; }

# 1. Sleep screen: point the built-in sleep-screen folder at the homepage
TARGET=""
for d in /usr/share/blanket/screensaver /opt/amazon/screen_saver/600x800 /opt/amazon/screen_saver; do
  [ -d "$d" ] && [ -z "$TARGET" ] && TARGET="$d"
done
if [ -n "$TARGET" ]; then
  grep -q " $TARGET " /proc/mounts && umount "$TARGET" >> "$LOG" 2>&1
  rm -rf "$SS"; mkdir -p "$SS"
  for f in "$TARGET"/*; do
    n=$(basename "$f")
    case "$n" in *.png|*.PNG) cp "$DIR/base.png" "$SS/$n" ;; *) cp -a "$f" "$SS/$n" 2>/dev/null ;; esac
  done
  mount --bind "$SS" "$TARGET" >> "$LOG" 2>&1 && log "sleep screen switched ($TARGET)" || log "sleep screen switch FAILED"
fi

# 2. Refresh daemon (only one at a time)
if [ -f /tmp/kindle-home.pid ] && kill -0 "$(cat /tmp/kindle-home.pid)" 2>/dev/null; then
  echo "Kindle Home is already running."
else
  cd /
  if command -v setsid >/dev/null 2>&1; then setsid sh "$DIR/daemon.sh" >/dev/null 2>&1 &
  else nohup sh "$DIR/daemon.sh" >/dev/null 2>&1 & fi
  echo "Kindle Home is on. Press the power button to see it."
fi
log "curl: $(command -v curl) | lipc: $(command -v lipc-wait-event) | setsid: $(command -v setsid)"
