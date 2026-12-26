#!/bin/zsh
# Runs what was left on 23 December 2026 after the disk of the computer became full: the check of Qwen3Guard, the rest of Granite, Llama Guard and ShieldGemma.
# One filter at a time. A run is paused when less than 1 GB is free and continues from its saved results when 2.5 GB are free.
cd "$(dirname "$0")/.."
free() { df -m /System/Volumes/Data | tail -1 | awk '{print $4}'; }
say() { echo "$(date +%H:%M:%S) $*"; }
go() {
  until tail -1 logs/run_$1.log 2>/dev/null | grep -q "^$1 finished"; do
    until (( $(free) > 2500 )); do sleep 20; done
    .venv/bin/python code/10_run_filter.py $1 >> logs/run_$1.log 2>&1 & p=$!
    while kill -0 $p 2>/dev/null; do sleep 10; if (( $(free) < 1000 )); then say "$1 paused, $(free) MB free"; kill $p; sleep 60; fi; done
    wait $p; tail -1 logs/run_$1.log | grep -q "^$1 finished" || { say "$1 stopped before the end"; sleep 30; }
  done
  say "$1 finished"
}
check() { until .venv/bin/python code/10b_check_filter.py $1 --remove > logs/check_$1.log 2>&1; do say "$1 check failed: $(tail -1 logs/check_$1.log | cut -c1-120)"; sleep 120; done; say "$1 checked: $(grep problems logs/check_$1.log)"; }
check qwen3guard
go granite; check granite
for k in llamaguard shieldgemma; do .venv/bin/python code/06c_download_gated.py $k >> logs/gated.log 2>&1; say "$k downloaded"; go $k; check $k; done
say "all filters finished"
