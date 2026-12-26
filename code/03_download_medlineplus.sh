#!/bin/zsh
# MedlinePlus health topics in English and Spanish, National Library of Medicine, public domain.
cd "$(dirname "$0")/../data_raw/health"
f=mplus_topics_2026-12-18.xml
[ -f $f ] || { curl -sS -L -f --retry 5 -C - -o $f.part "https://medlineplus.gov/xml/$f" && mv $f.part $f }
echo done
