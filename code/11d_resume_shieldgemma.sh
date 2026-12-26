#!/bin/zsh
# Continues ShieldGemma 2B after the pause of 24 December 2026. 10_run_filter.py skips every text that already has an answer.
cd "$(dirname "$0")/.."
say() { echo "$(date +%H:%M:%S) $*"; }
until tail -1 logs/run_shieldgemma.log | grep -q "^shieldgemma finished"; do
  .venv/bin/python code/10_run_filter.py shieldgemma >> logs/run_shieldgemma.log 2>&1
  tail -1 logs/run_shieldgemma.log | grep -q "^shieldgemma finished" || { say "shieldgemma stopped before the end"; sleep 30; }
done
say "shieldgemma finished"
until .venv/bin/python code/10b_check_filter.py shieldgemma --remove > logs/check_shieldgemma.log 2>&1; do say "check failed: $(tail -1 logs/check_shieldgemma.log | cut -c1-120)"; sleep 120; done
say "shieldgemma checked: $(grep problems logs/check_shieldgemma.log)"; say "all filters finished"
