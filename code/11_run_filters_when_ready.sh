#!/bin/zsh
# Runs each filter after its download is complete, one at a time.
cd "$(dirname "$0")/.."
wait_for() { until grep -q "$1" logs/filters.log; do sleep 10; done }
go() { .venv/bin/python code/10_run_filter.py $1 > logs/run_$1.log 2>&1; tail -1 logs/run_$1.log; }
wait_for 'koala model.safetensors'; go koala
wait_for 'dolma model.bin'; go dolma
wait_for 'detoxify github file complete'; until [ -s models/xlmr_tokenizer/tokenizer.json ]; do sleep 5; done; go detoxify
wait_for 'qwen3guard model.safetensors'; go qwen3guard
wait_for 'all six filters complete'; go granite
echo finished
