#!/bin/sh
# Kindle Home daemon: keeps the homepage on the sleep screen and refreshes it every 30 min.
#  - when the Kindle goes to sleep: paste the current time phrase + battery onto the homepage
#  - while asleep: wake at every :00 / :30, fetch the newest homepage (weather, date), redraw
# Started by the "Kindle Home" scriptlet. Stops on restart.
DIR=/mnt/us/kindle-home
LOG=$DIR/log.txt
URL=https://pechchanchon02-cmd.github.io/kindle-home/base.png
PIDF=/tmp/kindle-home.pid
EIPS=$(command -v eips || echo /usr/sbin/eips)

log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> "$LOG"; sync; }
# keep the log small
[ -f "$LOG" ] && [ "$(wc -c < "$LOG")" -gt 200000 ] && tail -n 400 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"

echo $$ > "$PIDF"
read TX TY BX BY < "$DIR/layout.txt"
log "== daemon start pid $$ (time at $TX,$TY battery at $BX,$BY)"

slot() { h=$(date +%H); m=$(date +%M); m=${m#0}; [ "$m" -ge 30 ] && echo "${h}30" || echo "${h}00"; }
battery() {
  b=$(lipc-get-prop com.lab126.powerd battLevel 2>/dev/null)
  [ -z "$b" ] && b=$(gasgauge-info -c 2>/dev/null | tr -dc '0-9')
  [ -z "$b" ] && b=0
  b=$(( (b + 2) / 5 * 5 )); [ "$b" -gt 100 ] && b=100
  printf '%03d' "$b"
}
draw() {   # $1 = full -> redraw the whole homepage first
  [ "$1" = full ] && [ -f "$DIR/base.png" ] && "$EIPS" -f -g "$DIR/base.png" >/dev/null 2>&1
  s=$(slot); b=$(battery)
  "$EIPS" -g "$DIR/time/$s.png" -x "$TX" -y "$TY" >/dev/null 2>&1
  "$EIPS" -g "$DIR/batt/$b.png" -x "$BX" -y "$BY" >/dev/null 2>&1
  log "drew $1 slot $s battery $b%"
}
secs_to_next_slot() { m=$(date +%M); m=${m#0}; s=$(date +%S); s=${s#0}; echo $(( (30 - m % 30) * 60 - s + 20 )); }
asleep() { lipc-get-prop com.lab126.powerd state 2>/dev/null | grep -qi screensaver; }

fetch() {
  was=$(lipc-get-prop com.lab126.cmd wirelessEnable 2>/dev/null)
  [ "$was" = 0 ] && lipc-set-prop com.lab126.cmd wirelessEnable 1
  i=0
  while [ $i -lt 30 ]; do
    lipc-get-prop com.lab126.wifid cmState 2>/dev/null | grep -q CONNECTED && break
    sleep 2; i=$((i + 2))
  done
  if curl -k -s -L -m 40 -o "$DIR/base.new.png" "$URL" && [ "$(wc -c < "$DIR/base.new.png")" -gt 5000 ]; then
    mv "$DIR/base.new.png" "$DIR/base.png"
    for f in "$DIR"/ss/*.png; do cp "$DIR/base.png" "$f"; done
    log "fetched new homepage (wifi after ${i}s)"
  else
    rm -f "$DIR/base.new.png"; log "fetch failed (wifi state: $(lipc-get-prop com.lab126.wifid cmState 2>&1))"
  fi
  [ "$was" = 0 ] && lipc-set-prop com.lab126.cmd wirelessEnable 0
}

lipc-wait-event -m com.lab126.powerd goingToScreenSaver,readyToSuspend,wakeupFromSuspend,outOfScreenSaver 2>>"$LOG" |
while read -r ev rest; do
  case "$ev" in
    goingToScreenSaver)
      sleep 2; draw part ;;
    readyToSuspend)
      n=$(secs_to_next_slot)
      lipc-set-prop -i com.lab126.powerd rtcWakeup "$n" >> "$LOG" 2>&1
      log "sleeping, wake in ${n}s" ;;
    wakeupFromSuspend)
      if asleep; then
        lipc-set-prop -i com.lab126.powerd deferSuspend 60 >/dev/null 2>&1
        fetch; draw full
      fi ;;
    outOfScreenSaver)
      log "awake" ;;
  esac
done
log "== daemon stopped"
