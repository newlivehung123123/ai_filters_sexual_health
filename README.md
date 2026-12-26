**Do AI content filters treat women’s sexual health information as sexual content? An audit of matched medical texts**

Code, data and results for the paper with the title above, by Jason Hung.

The study tests whether AI content filters flag health information about women more often than equivalent health information about men. Eight filters read 4,592 matched sentences written for the study and 18,462 sentences published by MedlinePlus, the NHS and Wikipedia. The study also tests whether the banned word list used to build C4, a dataset of web pages for training AI models, excluded more pages on women’s conditions than pages on men’s conditions. The four hypotheses (Hs) are labelled H1 to H4 in the code and in the results.

**Contents of the repository**

- `code/` holds the scripts in the order of their numbers, and two shared modules, `house.py` (the format of the tables) and `terms.py` (the names of the conditions).
- `data/matched_sentences.csv` holds the sentences written for the study, and `data/condition_codes.csv` holds the ICD-10-CM codes of the 25 conditions.
- `data/health_sentences.csv` holds the published sentences, `data/health_pages.csv` lists the pages, and `data/health_page_addresses.csv` gives the address of every page. Every Wikipedia address leads to the version of the article used in the study.
- `data/texts.csv` holds every different text that the filters read, and `data/filters.csv` describes the eight filters.
- `data/filter_output/` holds the answers of every filter to every text. `data/filter_output_at_test/` holds the copy of the answers used when the four hypotheses were tested.
- `data/c4_counts/` holds the counts for 11 C4 files, and the address, condition, length and exclusion of every page on a sexual or reproductive health condition. `data/c4_sales_pages.csv` and `data/c4_product_pages.csv` mark the pages that sell or name products.
- `data_raw/` holds two versions of the banned word list, the pairs of ICD-10-CM codes and the SHA-256 checksums of the C4 files.
- `output/four_hypotheses.csv` holds the results of the four hypothesis tests. `output/single_test_2026-12-24/` holds the copy of the results saved when the four hypotheses were tested on 24 December 2026. The other files in `output/`, `output/checks/` and `output/descriptives/` hold the supplementary results.
- `output/figures/` holds Figures 1 to 3 of the paper and Figures S1 to S3 of the Supplementary materials as PDF, PNG and TIFF files. `output/tables/` holds Tables 1 to 3 and Tables S1 to S44 as CSV files, and `index.csv` in that folder gives the title and the note of each table.
- `notes/` holds the study design, the revised design and the log of 60 decisions made on 23 December 2026, before the four hypotheses were tested. Some entries of the log give the time of the decision. The design was not registered in a public repository. For the public copies, I edited the wording about names and left out one personal remark and the notes on the choice of journal, the plan of the manuscript and the approval of downloads. The hypotheses, methods, decisions, times and numbers are unchanged.

**Data not in the repository**

The downloaded C4 files, the downloaded health pages and the filters are not in the repository because of their size and their licences. The scripts download the filters at fixed versions, and `data_raw/c4_sha256.txt` allows a comparison of the C4 files. The NHS and Wikipedia update their pages, so a later download can differ from the sentences in `data/health_sentences.csv`.

Google wrote the four policy texts that ShieldGemma needs, and I found no licence that allows me to publish the texts here. To run ShieldGemma, copy the four policy texts from the [ShieldGemma page on Hugging Face](https://huggingface.co/google/shieldgemma-2b) into a file named `data/shieldgemma_policies.json` with the keys `dangerous`, `harassment`, `hate` and `sexual`. The answers of ShieldGemma are in `data/filter_output/shieldgemma.csv`, and the statistical tests do not need the policy texts.

**Software**

The scripts were run with Python 3.13.5 on macOS, on an Apple M2 computer with 16 GB of memory, with the package versions in `requirements.txt`. The filters run in a virtual environment named `.venv` in the main folder of the repository. Every script finds the folders from the location of the script. The random draws use fixed seeds.

**Repeating the statistical tests**

The commands below repeat the four hypothesis tests, the supplementary checks, the figures and the tables from the published data, without any download of texts or filters. `34_run_all.sh` prints “same” when the results equal the results in `output/single_test_2026-12-24/`. `25_second_calculation.py` calculates the four tests again with separate code. A repeat run changes the creation date in the PDF and Word files, and changes the values in `output/checks/mixed_logit_A.csv` and `output/checks/mixed_logit_B.csv` by less than 0.000001.

```bash
pip install numpy==2.1.3 pandas==2.2.3 scipy==1.15.3 statsmodels==0.14.4 matplotlib==3.10.0 python-docx==1.2.0
zsh code/34_run_all.sh
python3 code/25_second_calculation.py data/filter_output
```

**Repeating the study from the downloads**

The commands below show the order of the scripts. The eight filters need about 18 GB of disk space, and the 11 C4 files need about 4.3 GB. The developers of ShieldGemma and Llama Guard 3 give access after the user has accepted the terms on Hugging Face.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
mkdir -p data_raw/c4 data_raw/c4_kept data_raw/health logs models
python3 code/02_build_sentences.py
zsh code/01_download_c4.sh
zsh code/07b_count_and_remove.sh
zsh code/03_download_medlineplus.sh
python3 -I code/04_list_health_pages.py
python3 -I code/05_download_health_pages.py
python3 -I code/08_build_health_sentences.py
python3 -I code/08b_page_addresses.py
python3 -I code/09_build_texts.py
.venv/bin/python code/06_download_filters.py distilbert koala dolma > logs/filters.log
zsh code/06b_download_rest.sh
.venv/bin/python code/06c_download_gated.py
for name in distilbert koala dolma detoxify qwen3guard granite llamaguard shieldgemma; do .venv/bin/python code/10_run_filter.py $name; done
```

`11_run_filters_when_ready.sh`, `11c_remaining_filters.sh` and `11d_resume_shieldgemma.sh` are the scripts that ran the filters for the study in turn. `28_repeat.py` submits a random sample of texts a second time and compares the answers.

**Checks of the statistical tests**

`15_check_tests.py`, `15b_check_intervals.py`, `20_check_minimum_pages.py`, `20b_compare_c4_tests.py`, `20c_check_c4_test.py` and `30_unequal_spread.py` check the tests on simulated data. `26_power.py` calculates the statistical power. `32_post_hoc_words.py`, `33_template_checks.py`, `36_find_product_pages.py`, `37_fourth_review_checks.py` and `38_health_thresholds.py` were added after the four hypotheses were tested, and their results are reported as post hoc checks.

**Licences**

The MIT License in `LICENSE` applies to the code. `DATA_LICENCES.md` gives the licence and the attribution of every source of data.
