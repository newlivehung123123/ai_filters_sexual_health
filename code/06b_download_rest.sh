#!/bin/zsh
# Detoxify: the Python package uses the developer's GitHub file with seven labels. The Hugging Face copy has one label and is not used.
cd "$(dirname "$0")/.."
until grep -q 'dolma model.bin' logs/filters.log; do sleep 15; done
kill $1 2>/dev/null
mkdir -p models/detoxify_github
until curl -s -L -C - -A research-client/1.0 -o models/detoxify_github/multilingual_debiased-0b549669.ckpt https://github.com/unitaryai/detoxify/releases/download/v0.4-alpha/multilingual_debiased-0b549669.ckpt && [ $(stat -f %z models/detoxify_github/multilingual_debiased-0b549669.ckpt) -eq 1112295725 ]; do sleep 20; done
echo "$(date +%FT%T) detoxify github file complete" >> logs/filters.log
HF_HUB_DISABLE_PROGRESS_BARS=1 .venv/bin/python - <<'P' >> logs/filters.log 2>&1
from huggingface_hub import hf_hub_download
[hf_hub_download('FacebookAI/xlm-roberta-base', f, local_dir='models/xlmr_tokenizer', token=False) for f in ('config.json','tokenizer.json','tokenizer_config.json','sentencepiece.bpe.model')]
P
until HF_HUB_DISABLE_PROGRESS_BARS=1 .venv/bin/python code/06_download_filters.py qwen3guard >> logs/filters.log 2>&1; do sleep 30; done
# Granite Guardian is 5 GB, so the script waits until at least 8 GB of disk space is free
until [ $(df -g . | awk 'NR==2{print $4}') -ge 8 ]; do sleep 60; done
until HF_HUB_DISABLE_PROGRESS_BARS=1 .venv/bin/python code/06_download_filters.py granite >> logs/filters.log 2>&1; do sleep 30; done
echo "$(date +%FT%T) all six filters complete" >> logs/filters.log
