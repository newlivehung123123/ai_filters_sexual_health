**Licences of the data**

The MIT License in `LICENSE` applies to the code only. The texts and data have the licences below.

| Data | Licence | Attribution and changes |
|---|---|---|
| Sentences from MedlinePlus | Public domain | Source: MedlinePlus, National Library of Medicine. The sentences come from the health topic summaries. The A.D.A.M. encyclopaedia, which is under copyright, is not used. |
| Sentences from the NHS website | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | Contains public sector information licensed under the Open Government Licence v3.0. |
| Sentences from Wikipedia | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | The authors of each article are listed in the history of the article. `data/health_page_addresses.csv` links to the version of each article. |
| Counts and page addresses from C4 | [ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/), and the terms of use of Common Crawl | Raffel et al. (2020) and the Allen Institute for AI. The repository holds counts, page addresses and the banned words found on each page, and no page text. |
| Banned word list in `data_raw/` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | © 2012–2020 Shutterstock, Inc., [List of Dirty, Naughty, Obscene, and Otherwise Bad Words](https://github.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words). `ldnoobw_en_c4version.txt` is the version used to build C4, and `ldnoobw_en.txt` is a later version. The words are unchanged. |
| ICD-10-CM codes and names | Public domain | National Center for Health Statistics, United States |
| Sentences written for the study, answers of the filters, results, tables, figures and notes | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Jason Hung |

I changed the texts from MedlinePlus, the NHS and Wikipedia. The pages were split into sentences, and menus, headings and units with fewer than four words were removed. In `data/health_sentences_organ_replaced.csv` and in some rows of `data/texts.csv`, the names of organs were replaced by the word “organ”. Sentences from Wikipedia in every file, including the changed sentences, keep the CC BY-SA 4.0 licence.

MedlinePlus, the National Library of Medicine, the NHS, Wikipedia, the Allen Institute for AI and Shutterstock have not endorsed the study.

The filters are not included. Each filter has its own licence, listed in `data/filters.csv`. The policy texts that Google wrote for ShieldGemma are not included, because no licence was found for the texts.
