#!/bin/sh
# Kindle Home: show the homepage picture and keep the Kindle UI from drawing over it.
# Tap the screen or press the power button to go back to the normal Kindle.
# The Kindle UI takes 30-60 s to come back; if it isn't back after 2 min we reboot.
DIR=/mnt/us/kindle-home
LOG=$DIR/log.txt
IMG=$DIR/home.png
FLAG=/tmp/kindle-home.stop
EIPS=$(command -v eips || echo /usr/sbin/eips)

log() { echo "$(date +%H:%M:%S) $*" >> "$LOG"; sync; }
gui_running() { status "$GUI" 2>/dev/null | grep -q "start/running"; }

log "== start (pid $$)"
log "user: $(id)"
log "PATH: $PATH"
for n in /sys/class/input/event*/device/name; do log "$n: $(cat "$n" 2>/dev/null)"; done

# Pause the Kindle interface (job is "framework" on 5.12, "lab126_gui" on newer firmware)
if status framework >/dev/null 2>&1; then GUI=framework; else GUI=lab126_gui; fi
log "gui job: $GUI, status: $(status "$GUI" 2>&1)"
stop "$GUI" >> "$LOG" 2>&1
log "after stop: $(status "$GUI" 2>&1)"
sleep 3

"$EIPS" -c
"$EIPS" -f -g "$IMG" >> "$LOG" 2>&1
log "image shown"

# Wait for any tap or button press
rm -f "$FLAG"
sleep 1
for d in /dev/input/event*; do
  ( dd if="$d" of=/dev/null bs=16 count=1 2>/dev/null; log "input from $d"; touch "$FLAG" ) &
done
while [ ! -f "$FLAG" ]; do sleep 1; done
for p in $(ps | grep 'dd if=/dev/input' | grep -v grep | awk '{print $1}'); do kill "$p" 2>/dev/null; done

# Bring the Kindle back, with a message so the wait isn't a blank screen
"$EIPS" -c
"$EIPS" 12 30 "Waking up your Kindle..."
"$EIPS" 12 32 "(about 30-60 seconds)"
log "starting $GUI"
start "$GUI" >> "$LOG" 2>&1
i=0
while [ $i -lt 120 ]; do
  if gui_running; then log "$GUI running after ${i}s"; break; fi
  sleep 5; i=$((i + 5))
done
if ! gui_running; then
  log "$GUI not back after 120s: $(status "$GUI" 2>&1) -> rebooting"
  "$EIPS" 12 34 "Restarting Kindle..."
  sync; reboot
fi
log "== back to Kindle"
