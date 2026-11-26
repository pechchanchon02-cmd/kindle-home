#!/bin/sh
# Name: Homepage Sleep Screen
# Author: Pech
# Makes the Kindle's built-in sleep screens show the homepage picture.
# Nothing is changed permanently: a restart undoes it. Tap again after a restart.
DIR=/mnt/us/kindle-home
LOG=$DIR/log.txt
IMG=$DIR/home.png
SS=$DIR/ss
log() { echo "$(date +%H:%M:%S) $*" >> "$LOG"; sync; }

log "== sleep-screen switch"
TARGET=""
for d in /usr/share/blanket/screensaver /opt/amazon/screen_saver/600x800 /opt/amazon/screen_saver; do
  if [ -d "$d" ]; then log "found $d:"; ls -la "$d" >> "$LOG" 2>&1; [ -z "$TARGET" ] && TARGET="$d"; fi
done
log "mounts: $(grep -E 'blanket|screen_saver' /proc/mounts)"

if [ -z "$TARGET" ]; then
  log "no sleep-screen folder found"
  echo "Couldn't find the sleep-screen folder."
  echo "Plug the Kindle in so Claude can read the log."
  exit 0
fi

# Already switched? (tapping twice is harmless)
if grep -q " $TARGET " /proc/mounts; then umount "$TARGET" >> "$LOG" 2>&1; fi

# Same file names as the originals, every one showing the homepage
rm -rf "$SS"; mkdir -p "$SS"
for f in "$TARGET"/*; do
  n=$(basename "$f")
  case "$n" in *.png|*.PNG) cp "$IMG" "$SS/$n" ;; *) cp -a "$f" "$SS/$n" 2>/dev/null ;; esac
done
log "made $(ls "$SS" | wc -l) files in $SS"

if mount --bind "$SS" "$TARGET" >> "$LOG" 2>&1; then
  log "bind mount OK on $TARGET"
  echo "Done! Press the power button to see your homepage."
else
  log "bind mount FAILED"
  echo "That didn't work. Plug the Kindle in so Claude can read the log."
fi
