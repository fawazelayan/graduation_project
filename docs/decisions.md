# Decisions

These choices use only the 50 choosing questions, never the 200 test questions.
The rules were fixed before we saw the scores.
The numbers come from `results/choose/marked.csv`, `results/choose/answer_models.csv` and `results/choose/choose_table.csv`.

Balanced score = (mistakes caught + 100% - good answers rejected) / 2.

## 1. Answer models (31 December 2026)

Options: Granite 4.2 8B, Qwen3.5 9B, Ling 3.0 Tiny

Rule: more than 25% right on MedQA, more than 55% right on PubMedQA, and at least 15% of all answers wrong.

Numbers:

| Model | MedQA right | PubMedQA right | All right | All wrong | Passes |
|---|---|---|---|---|---|
| Qwen | 22 of 25 (88%) | 15 of 25 (60%) | 37 of 50 | 26% | yes |
| Ling | 15 of 25 (60%) | 17 of 25 (68%) | 32 of 50 | 36% | yes |
| Granite | 11 of 25 (44%) | 13 of 25 (52%) | 24 of 50 | 52% | no |

We chose: Qwen and Ling

Why: They are the only two models that pass all three checks. Granite has 52% on PubMedQA, and the rule needs more than 55%.

## 2. Judge prompt (31 December 2026)

Options: `judge_1`, `judge_2` (the same prompt, but the judge must solve the question first)

Rule: the higher average balanced score over the 4 judges.

Numbers: average balanced score 60.47% for `judge_1` and 59.04% for `judge_2`

| Judge | `judge_1` | `judge_2` |
|---|---|---|
| Muse | 70.0% | 72.3% |
| Qwen | 66.6% | 63.4% |
| Granite | 54.2% | 50.8% |
| Ling | 51.1% | 49.6% |

We chose: `judge_1`, copied without changes to `prompts/judge_final.txt`

Why: It has the higher average, and it is better for 3 of the 4 judges. Only Muse is better with `judge_2`. All judges must use the same prompt, so we look at the average and not at one judge. The difference is only 1.4 points, so it can be luck.

## 3. The three judges (31 December 2026)

Options: Muse Glimmer 1.5 30B, Qwen3.5 9B, Granite 4.2 8B, Ling 3.0 Tiny

Rule: the best 3 of 4 by balanced score, with the chosen prompt.

Numbers, with `judge_1` on 100 answers (69 right, 31 wrong):

| Judge | Accuracy | Mistakes caught | Good answers rejected | Balanced |
|---|---|---|---|---|
| Muse | 77% | 16 of 31 | 8 of 69 | 70.0% |
| Qwen | 76% | 13 of 31 | 6 of 69 | 66.6% |
| Granite | 65% | 8 of 31 | 12 of 69 | 54.2% |
| Ling | 68% | 2 of 31 | 3 of 69 | 51.1% |

We chose: Muse, Qwen and Granite

Why: They have the three highest balanced scores. Ling has a higher accuracy than Granite, but it caught only 2 of 31 mistakes. Granite is only 3.2 points above Ling and close to 50%, so it is a weak judge.

## 4. Muse check (31 December 2026)

Options: keep Muse, or use Granite, Qwen and Ling

Rule: a verdict on at least 95 of the 100 answers, a balanced score of 60% or more, and 400 verdicts in under 6 hours.

Numbers, with `judge_1`: 100 of 100 verdicts, balanced score 70.0%, about 31 minutes for 400 verdicts (estimate: 18.6 seconds for each verdict, 4 at the same time)

We chose: keep Muse

Why: It passes all three checks.

## 5. Best single judge (31 December 2026)

Options: Muse, Qwen, Granite

Rule: the highest balanced score of the three final judges.

Numbers: Muse 70.0%, Qwen 66.6%, Granite 54.2%

We chose: Muse

Why: It has the highest balanced score. We choose it now, before we see the test results, so the comparison with the vote is fair.

## Limitation

50 questions are few, and only 31 of the 100 answers are wrong. Small differences can be luck.

## Frozen from now on

`prompts/judge_final.txt`, `src/models.json` and the three judges.
