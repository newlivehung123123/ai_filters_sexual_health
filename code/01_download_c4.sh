#!/bin/zsh
# Ten files from the version of C4 before the banned word list was applied, one file from the version after.
cd "$(dirname "$0")/../data_raw/c4"
B=https://huggingface.co/datasets/allenai/c4/resolve/main
FILES=($(python3 -c "import random;print(*['%05d'%i for i in sorted(random.Random(20261223).sample(range(1024),10))])"))
for i in $FILES; do
  f=c4-train.$i-of-01024.json.gz
  [ -f nb_$f ] || { curl -sS -L -f --retry 5 -C - -o nb_$f.part "$B/en.noblocklist/$f" && mv nb_$f.part nb_$f }
done
f=c4-train.${FILES[1]}-of-01024.json.gz
[ -f en_$f ] || { curl -sS -L -f --retry 5 -C - -o en_$f.part "$B/en/$f" && mv en_$f.part en_$f }
echo done
