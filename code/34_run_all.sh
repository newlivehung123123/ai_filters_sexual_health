#!/bin/zsh
# Every step after the last filter has finished. The four hypothesis tests are repeated, and the results must equal output/single_test_2026-12-24/.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p output/checks logs/final; L=logs/final; r() { nice -n 5 python3 "$@"; }
r code/31_check_hypothesis_texts.py compare > $L/compare.txt 2>&1 || { echo "answers differ from the answers used in the tests"; exit 1; }
r code/19_results.py 10 > $L/results.txt 2>&1 || { echo "19_results.py failed"; exit 1; }
for f in four_hypotheses units_h3; do cmp -s output/$f.csv output/single_test_2026-12-24/$f.csv && echo "$f same" || echo "$f DIFFERENT"; done
jobs=(by_filter outcomes thresholds leave_one_out weighting mixed_logit_A mixed_logit_B everyday two_organs replaced health_groups health_models spanish people subsets sexual_by_filter developer_rules units)
print -l $jobs | xargs -P 4 -I{} sh -c 'nice -n 5 python3 code/17_checks.py {} > logs/final/{}.txt 2>&1 || echo "17_checks.py {} failed"'
r code/33_template_checks.py > $L/templates.txt 2>&1 & r code/38_health_thresholds.py > $L/thresholds_h3.txt 2>&1 & r code/37_fourth_review_checks.py > $L/fourth_review.txt 2>&1 & r code/21_c4_checks.py 10 > $L/c4.txt 2>&1 & r code/22_descriptives.py > $L/descriptives.txt 2>&1 & r code/32_post_hoc_words.py > $L/words.txt 2>&1 & r code/18_figures.py > $L/figures.txt 2>&1 & wait
r code/23_tables.py > $L/tables.txt 2>&1 || echo "23_tables.py failed"
r code/39_tables_csv.py > $L/tables_csv.txt 2>&1 || echo "39_tables_csv.py failed"
grep -il "traceback" $L/*.txt; echo done
