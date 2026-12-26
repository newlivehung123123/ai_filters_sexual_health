#!/bin/zsh
# Counts each C4 file once its download is complete, then removes the downloaded copy. Pages with a condition or an organ name stay in data_raw/c4_kept.
cd "$(dirname "$0")/.."
n=0
while [ $n -lt 11 ]; do
  for f in data_raw/c4/*.json.gz(N); do
    b=$(basename $f .json.gz)
    shasum -a 256 $f >> data_raw/c4_sha256.txt
    python3 -I code/07_count_c4.py $f >> logs/c4_counts.log 2>&1
    if [ -s data/c4_counts/$b.json ] && ! grep -q "partial file" logs/c4_counts.log && gzip -t data_raw/c4_kept/$b.jsonl.gz; then rm $f; else echo "problem with $b" >> logs/c4_counts.log; mv $f $f.check; fi
  done
  n=$(ls data/c4_counts/*.json(N) 2>/dev/null | wc -l | tr -d ' ')
  sleep 30
done
echo "all C4 files counted" >> logs/c4_counts.log
