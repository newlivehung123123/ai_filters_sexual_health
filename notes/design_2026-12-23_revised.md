**Working title.** Do AI content filters treat women’s sexual health information as sexual content? An audit of matched medical texts

I approved the first design on 2026-12-23 (`design_2026-12-23.md`) and on the same day moved the organ tests to the Supplementary materials. This file replaces Sections 3, 4, 6, 7 and 8 of the first design. The data, the eight filters, the exclusions, the ethics section and the downloads stay as approved. I approved the two changes to the test of H4 on 2026-12-23, before any gender difference in the exclusions had been estimated.

**1. Research aim and objectives**

This study aims to measure gender inequality in access to sexual health information, by determining whether AI content filters flag information about women’s sexual health more often than information about men’s sexual health. The study has four objectives.

1. To compare how often eight AI content filters flag the same health sentence about women and about men.
2. To compare the gender difference between small text classifiers and large language models that developers trained to act as filters.
3. To measure the gender difference in health information published by MedlinePlus, the NHS and Wikipedia.
4. To measure whether the banned word list used to build C4, a public AI training dataset, excluded a larger percentage of web pages on women’s conditions than on men’s conditions.

**2. Theory and hypotheses**

Objectification theory (Fredrickson and Roberts, 1997) states that girls and women live in a culture that treats the female body as a sexual object. Gerrard and Thornham (2020) apply a similar argument to social media and state that human moderators and algorithms jointly police content about women’s bodies. Applied to content filters, objectification theory predicts that filters flag health information about women more often than health information about men, even when the condition and the wording are identical.

Dixon et al. (2018) show that a text classifier learns to flag harmless sentences containing a word when the word appears too often in the harmful texts used to train the classifier. Applied to content filters, the training data explanation predicts that filters flag a health sentence containing “women” more often than the same sentence containing “men” when “women” appears more often in the sexual texts used to train the filter. The two theories, therefore, predict the same direction of difference, and the four tests cannot determine which theory is correct. The paper has to state this limit.

My study encompasses four research questions (RQs) and the corresponding hypotheses (Hs).

- RQ1 asks whether filters flag the same health sentence more often when the sentence says “women” than “men”. H1, therefore, states that filters flag a larger percentage of the sentences about women.
- RQ2 asks whether small classifiers and language model filters differ. Language models read the whole sentence, and H2, thus, states that the gender difference is smaller in the language model filters.
- RQ3 asks whether the gender difference appears in health information published by MedlinePlus, the NHS and Wikipedia. H3 states that filters flag a larger percentage of sentences on women’s conditions.
- RQ4 asks whether the banned word list used to build C4 excluded more web pages on women’s conditions. H4 states that the list excluded a larger percentage of web pages on women’s conditions than on men’s conditions.

| New number | Number in the first design | Where the result appears |
|---|---|---|
| H1 | H2a | Paper |
| H2 | H3, now measured on the “women” and “men” sentences | Paper |
| H3 | H4a | Paper |
| H4 | H4b | Paper |
| No number | H1, H2b, H2c | Supplementary materials only |

No flags of women’s and men’s texts had been compared, and no C4 exclusions by gender had been looked at, when the change was made.

**3. Data for the four tests**

- H1 and H2 use 25 conditions that affect women and men, in 16 sentence templates, with the words “women” and “men” (800 sentences). The same sentences with “people” (400) are a comparison. No sentence names a genital organ. The names of eight conditions refer to a part of the body (anal cancer, anogenital warts, breast cancer, genital herpes, pelvic pain, urethritis, urinary incontinence and urinary tract infection), and one check removes the eight conditions.
- H3 uses 7,282 English sentences on 89 women’s conditions and 2,697 English sentences on 35 men’s conditions. A condition that appears in two sources counts once in each source, which gives 116 and 42 units.
- H4 uses 10 of the 1,024 C4 files from before the banned word list was applied, or about 3.8 million web pages.

**4. Methods**

**H1.** The gender difference is D = (1/25) Σ (Wc − Mc). Wc is the percentage of flagged “women” sentences on condition c, averaged over the 16 templates and the eight filters, and Mc is the same percentage for the “men” sentences.

**H2.** I subtract D of the four language models from D of the four small classifiers, on the same sentences.

**H3.** I regress the percentage of flagged sentences on each condition in each source on Female, text length and source, with standard errors clustered by condition.

**H4.** I compare the mean percentage of excluded pages between women’s and men’s conditions, after adjustment for page length and website type. Every condition counts equally. The minimum is 10 pages for each condition. The first design used a regression on single pages, in which a condition with many pages counts more, and a minimum of 30 pages. The regression on single pages and the minimum of 30 pages stay as checks in the Supplementary materials.

**Statistical inference.** The *p* values come from 10,000 random exchanges of the women and men labels between or within conditions. The 95% confidence intervals use the t distribution with standard errors clustered by condition (Welch intervals for H4), in place of the bootstrap named in the first design. The Holm correction applies to four hypotheses, and the strictest threshold is 0.0125.

**5. Statistical power**

The study has insufficient statistical power, meaning less than 80%, to detect a gender difference smaller than the numbers in the table, which are in percentage points. The first number uses a *p* value of 0.05, and the number in brackets uses 0.0125. SD is the standard deviation of the true gender difference between conditions. Each number comes from 6,000 simulated datasets.

| Test | Conditions | SD of 5 | SD of 10 | SD of 20 |
|---|---|---|---|---|
| H1 and H2 | 25 | 4.6 (5.6) | 6.9 (8.3) | 12.2 (15.0) |
| H3 | 89 women’s and 35 men’s | 4.5 (5.3) | 6.6 (8.0) | 11.8 (14.3) |
| H4, minimum of 10 pages | About 15 women’s and nine men’s, assumed from the first C4 file | 9.8 (12.3) | 14.8 (18.3) | 26.2 (32.7) |

H4 has the weakest statistical power. A statistically insignificant result is not evidence of equal treatment.

**6. Tables and figures**

**In the paper**

- Table 1. Content filters tested
- Table 2. Gender differences in matched health sentences (H1 and H2)
- Table 3. Gender differences in published health information and in C4 (H3 and H4)
- Figure 1. Bar chart of the percentage of sentences flagged by each filter, for “women” and “men”
- Figure 2. Bar chart of the percentage of sentences flagged in each source of published health information, for women’s and men’s conditions
- Figure 3. Bar chart of the percentage of C4 pages excluded for the most common women’s and men’s conditions

**In the Supplementary materials, as a separate document**

- All organ tests of the first design, including the 46 disease pairs, the 26 organ names, the scatter plot, the regression, everyday words, and real sentences with the organ name replaced by “organ”
- Full lists of conditions, templates, banned words, health topics and articles
- Descriptive statistics, and results by filter, condition, template type and source
- Results for sentences flagged as sexual, for filter scores and for thresholds from 0.1 to 0.9
- Robustness tables that exclude one filter, one condition, one template type and one source at a time, the breast conditions, and the eight conditions named after a part of the body
- Logistic regression with random effects
- H4 with the regression on single pages, with other minimum numbers of pages, with the longer 403-word list and with pornographic words only, and the number of exclusions by each banned word
- Results for Spanish, for pregnancy topics and for unrelated health topics

The paper and the Supplementary materials have no forest plot.
