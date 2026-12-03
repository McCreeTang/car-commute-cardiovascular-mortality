# Humanizer change report: manuscript_draft.md

**Skill applied:** academic-humanizer v0.3.3 (paper mode, Layers 1-5; Layer 6 not applicable).
**Target venue register:** Journal of Transport & Health (epidemiology/transport; expository but terse; 3,000-6,000 words main text).
**Source:** manuscript_draft.md (vd573591f). **Output:** manuscript_draft_humanized.md.
**Scope edited:** Abstract, Introduction, Methods, Results, Discussion, figure captions. Highlights, Conclusions and the Declarations paragraphs were audited and left unchanged (no patterns found). References, Data sources, all tables, Supplementary sections: untouched and verified byte-identical.

## 1. Audit summary (before editing)

| Pattern (skill layer) | Count found | Action |
|---|---|---|
| Em-dashes (L1) | 0 | none needed (112 en-dashes are all numeric ranges, e.g. 2010–2019; kept) |
| AI vocabulary: delve, underscore, pivotal, leverage, landscape, etc. (L1) | 0 | none |
| Participial "-ing" tails faking depth (L1) | 0 (2 regex hits were ordinary noun phrases) | none |
| Formulaic openers "In recent years", "Despite recent advances" (L2.5) | 0 | none |
| Connective chains Moreover/Furthermore/Additionally (L2.6) | 0 | none |
| Boilerplate emphasis "Notably", "It is worth noting" (L2.10) | 0 | none |
| Novelty padding "novel", "to the best of our knowledge" (L2.4) | 0 | none |
| Over-claiming verbs demonstrate/prove/establish (L2.1) | 0 in text ("confirm" appears only in a Declarations placeholder) | none |
| Empty intensifiers / vague magnitude (L2.3, L4) | 2: "lengthened substantially" (4.1); "reviews attribute" with one citation (4.3) | fixed, see 2b |
| Vague attribution (L1) | 1: "Evidence from another setting indicates" (Introduction) | fixed, see 2b |
| Unbacked empirical claim (L4) | 1: "the matched result was fragile to modest unmeasured confounding" (4.2); no sensitivity-to-confounding analysis exists in Results | fixed, see 2b |
| Clause-stacked sentences > 30 words (L2.11) | 80 of 274 sentences; 46 over 38 words | 20 split (one idea per sentence); 71 remain, nearly all enumerations (covariate lists, adjustment ladder, aims list) or statistics with their intervals, which the skill permits |
| Hedging to preserve (L3) | "suggests", "probably", "plausibly", "may", "is consistent with", "we do not interpret causally", "not shown to be driven by it" | all kept verbatim; no verb upgraded |

## 2. Changes made (27 exact string replacements)

### 2a. Sentence splits and tightening (no change of meaning)
| Location | Change |
|---|---|
| Abstract, Methods | "To make driving time the variable, we then related..." recast as "We then related..., so that driving time itself was the exposure, ..." (removes the dangling purpose opener). |
| Introduction, para 2 | 79-word colon-chained sentence on car time and risk factors split into three sentences; 63-word Warren/Basterra-Gortari/Kim sentence split at "whereas". |
| Introduction, para 3 | "Separately, anger is an acute trigger: ..." (58 words) split into three sentences; opener "Separately" replaced by "also". |
| 2.2 Data sources | 51-word semicolon list of national data sources split into two sentences. |
| 2.5 County panel models | "...; this step was also added after the main analysis." made a separate sentence. |
| 2.6 National county comparison | Suppression/estimation sentence split at the semicolon. |
| 2.8 Driving stress | "...per car-hour, and was excluded from all totals." split into two sentences. |
| 3.1 | Tract-level change sentence split before "The largest increases..."; home-value-growth sentence (56 words) split at the colon and "was not clearly accompanied by" shortened to "did not clearly go with". |
| 3.3 | Expected-effect sentence split before "That implies a mortality difference...". |
| 3.4 | 57-word change-model sentence split into three; matched-comparison sentence split into two. |
| 3.5 | 60-word by-age sentence split into three; post-2020 scenario sentence (51 words) split, with the assumption stated first. |
| 3.6 | "which shows that the weighted inverse estimate depends on the South" tightened to "so the weighted inverse estimate depends on the South". |
| 3.7 | Crash-composite sentence (48 words) split at the semicolon. |
| 4.1 | Principal-findings sentence reordered into two sentences (see also 2b). |
| 4.2 | "harmless to the individuals who make them: a worker..." split at the colon; suburban/rural sentence split at the semicolon. |
| 4.3 | 74-word literature sentence split into three; Japan sentence (47 words) split into two; final 60-word sentence split with "Our national estimates sit with the null cohorts" joined to the preceding clause. |
| Fig. 4 caption | Panel (a) and panel (c) descriptions each split at their semicolon. |

### 2b. Claims softened, matched to evidence, or given a pointer
| Location | Before | After | Reason |
|---|---|---|---|
| Introduction, para 1 | "Evidence from another setting indicates that higher rents near employment centres go with longer commutes (Ahrens and Lyons, 2020)." | "In Irish commuting data, higher rents near employment centres went with longer commutes (Ahrens and Lyons, 2020)." | Vague attribution; the setting is named in the cited paper's title. |
| 4.1 Principal findings | "Commutes ... lengthened substantially between 2010 and 2019" | "lengthened by nearly six minutes each way between 2010 and 2019" | Vague magnitude replaced by the result already stated in words in the Conclusions ("nearly six minutes each way"; Results: +5.71 minutes). Spelled out in words, so no digit token was added; see Deviations. |
| 4.2 Interpretation | "the matched result was fragile to modest unmeasured confounding" | "the matched result did not survive adjustment for multiple testing" | The original claim had no supporting analysis (no E-value or confounding sensitivity in Results). The replacement is backed by Section 3.4: "none remained significant after adjustment for multiple testing". |
| 4.3 Comparison | "reviews attribute this to ... (Ueshima, 2007)" | "a review attributes this to ... (Ueshima, 2007)" | Plural attribution supported by one citation. |

### 2c. Left unchanged on purpose
- Highlights, Conclusions, Declarations (including the generative-AI disclosure paragraph; its prose was already plain and it was not altered).
- "Time in cars is consistently associated with cardiovascular risk factors": kept, since three primary studies and a systematic review (Sugiyama et al., 2020) support "consistently".
- "The limitations are substantial.": kept as a frank topic sentence for an itemised paragraph.
- "What the national data do show is...": kept; it describes an observed pattern and the second clause is already hedged ("hard to reconcile").
- Enumerated aims (i)-(iv), the adjustment ladder in 2.6 and the sensitivity lists in 2.9: long by construction; left as single sentences.
- Technical terms "spatially robust", "confirmatory", "statistically null", "significant" (statistical sense): kept.

## 3. Voice and venue notes
- The draft already used the register the skill prescribes (neutral, first-person plural where an actor matters, passive where not, every estimate with its interval). No casualisation was introduced and no first-person opinion added.
- Sentence rhythm is now shorter in the Results and Discussion; mean sentence length in the edited scope fell from about 20 to 18.5 words, and sentences over 30 words from 80 to 71 (300 sentences after splitting).
- For Journal of Transport & Health the Discussion remains expository; the only wording that reads as interpretive beyond the data ("fragile to modest unmeasured confounding") was replaced with a statement the Results support.
- Spelling convention (British: centres, modelled, harmonised) was preserved throughout.

## 4. Number and citation check (script output)

Method: both files split at every `#`, `##`, `###` heading; within each section every number token (optional sign, optional $, digits with thousands separators, optional decimals, optional %) and every author-date citation ("Author, year", "Author and Author, year", "Author et al., year", multi-year forms) was extracted as a multiset and the symmetric difference printed.

```
Number/citation check. Tokens: digits with optional thousands separators, decimals, leading sign, $ and %; citations: '(Author, year)', 'Author and Author, year', 'Author et al., year' (multi-year forms kept). Trailing commas stripped from number tokens.
OK   | PREAMBLE | numbers 0->0 | citations 0->0
OK   | # Car-commute time and cardiovascular mortality: a San Francisco Bay Area burden model and a national county comparison | numbers 0->0 | citations 0->0
OK   | ## Highlights | numbers 6->6 | citations 0->0
OK   | ## Abstract | numbers 32->32 | citations 0->0
OK   | ## 1. Introduction | numbers 43->43 | citations 16->16
OK   | ## 2. Methods | numbers 0->0 | citations 0->0
OK   | ### 2.1 Design and setting | numbers 12->12 | citations 4->4
OK   | ### 2.2 Data sources | numbers 35->35 | citations 2->2
OK   | ### 2.3 Commute and housing trends | numbers 18->18 | citations 0->0
OK   | ### 2.4 Tract-level association models | numbers 15->15 | citations 2->2
OK   | ### 2.5 County panel models | numbers 9->9 | citations 1->1
OK   | ### 2.6 National county comparison | numbers 17->17 | citations 0->0
OK   | ### 2.7 Attributable burden model | numbers 29->29 | citations 5->5
OK   | ### 2.8 Driving stress and road rage | numbers 4->4 | citations 2->2
OK   | ### 2.9 Sensitivity analyses | numbers 3->3 | citations 0->0
OK   | ### 2.10 Ethics | numbers 0->0 | citations 0->0
OK   | ## 3. Results | numbers 0->0 | citations 0->0
OK   | ### 3.1 Commutes lengthened as home values rose | numbers 118->118 | citations 4->4
OK   | ### 3.2 Tract-level associations were inverse | numbers 20->20 | citations 0->0
OK   | ### 3.3 County panel estimates were imprecise | numbers 59->59 | citations 0->0
OK   | ### 3.4 Nationally, more car-commute time did not mean higher mortality | numbers 84->84 | citations 0->0
OK   | ### 3.5 Attributable burden was small under generic-sitting risk | numbers 124->124 | citations 0->0
OK   | ### 3.6 Sensitivity analyses | numbers 14->14 | citations 0->0
OK   | ### 3.7 Road rage could not be measured | numbers 14->14 | citations 0->0
OK   | ## 4. Discussion | numbers 0->0 | citations 0->0
OK   | ### 4.1 Principal findings | numbers 11->11 | citations 1->1
OK   | ### 4.2 Interpretation | numbers 8->8 | citations 0->0
OK   | ### 4.3 Comparison with previous work | numbers 13->13 | citations 11->11
OK   | ### 4.4 Strengths and limitations | numbers 8->8 | citations 0->0
OK   | ### 4.5 Implications | numbers 1->1 | citations 0->0
OK   | ## 5. Conclusions | numbers 1->1 | citations 0->0
OK   | ## Declarations | numbers 0->0 | citations 0->0
OK   | ## References | numbers 128->128 | citations 0->0
OK   | ### Data sources | numbers 37->37 | citations 10->10
OK   | ## Tables | numbers 369->369 | citations 1->1
OK   | ## Figures | numbers 137->137 | citations 1->1
OK   | ## Supplementary figures | numbers 43->43 | citations 0->0
OK   | ## Supplementary table | numbers 31->31 | citations 0->0
sections with differences: 0
total number tokens 1443 -> 1443; total citations 60 -> 60
```

Additional structural checks: heading list identical (True); all table rows identical (True); bold caption markers **Table N.** / **Fig. N.** identical (True); figure artifact references identical (True); References, Data sources, Tables, Supplementary figures and Supplementary table sections byte-identical (True); generative-AI declaration paragraph byte-identical (True); em-dashes in output: 0.

## 5. Word counts (headings excluded)

| Section | Before | After |
|---|---|---|
| 1. Introduction | 539 | 533 |
| 2. Methods | 1,798 | 1,802 |
| 3. Results | 2,050 | 2,043 |
| 4. Discussion | 1,084 | 1,092 |
| 5. Conclusions | 76 | 76 |
| **Introduction to Conclusions** | **5,547** | **5,546** |

The task brief quoted 5,554 for the original; the 7-word difference is counting convention (headings and sub-headings excluded here). Either way the main text is under the 6,000-word limit.

## 6. Deviations
- In 4.1, "substantially" was replaced with "nearly six minutes each way", written in words. This repeats a statement already present in the Conclusions and corresponds to the +5.71-minute result in Section 3.1; it adds no digit token and the number check is unchanged, but it is a restatement of a magnitude in a section that previously carried none. Revert to "lengthened between 2010 and 2019" if a strict reading of the no-added-numbers rule is preferred.
- The original "fragile to modest unmeasured confounding" was replaced rather than given an evidence pointer, because no analysis in the manuscript supports it. If a confounding sensitivity analysis (e.g. an E-value) exists in the project outputs, the original wording can be restored with a pointer to it.
- No other reductions in scope. All sections named in the brief were read in full and audited.
