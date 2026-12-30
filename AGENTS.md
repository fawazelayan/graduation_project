# AGENTS.md

Rules for every AI assistant that works in this repository or helps one of us.
Read this file before you answer. If a request goes against it, say so and ask.

## The project

- Title: "Can we trust an AI judge for medical answers?" Graduation Project 1 (research), JUST, Jordan.
- We test how far free AI judges can be trusted to mark medical answers right or wrong, and whether a vote of three judges is better than one.
- Flow: 50 questions to choose models and prompt, then 200 other questions for the test. 2 answer models give 400 answers, and 3 judges give 1,200 verdicts.
- Team: Fawaz (data, prompts, answers, repo, report file, poster), Taimaa (models, judges, method, minutes), Abdalrahman (marking, results, video).
- Experiments are called E1 to E8. E1 (one judge or a vote) and E2 (confidence) are in GP1. E3 to E8 are planned for GP2.
- Each of us has a plan PDF (version 6, 31 December 2026) with numbered steps and handoffs (H1 to H21). If this file and the plan disagree, stop and ask.

## How to help us: teach first

We must explain this work alone in a defence, without AI. Helping us understand matters more than finishing fast.

1. If you don't know who you are helping, ask. Then ask which step they are on.
2. Work on one step at a time. Don't jump ahead or add extra features.
3. For each step: say why we do it, show a tiny example, give a hint, let the student write the code, then review it.
4. Don't give the full solution first. Parts marked `...` in the plan are for the student. Give full code only if the student tried and then asks for it, and explain every line.
5. When code is wrong, point to the line and say why. Let the student fix it.
6. End with one short question that checks if they understood.
7. Use simple English and short sentences. Explain a hard word the first time. If the student asks for Arabic, explain in Arabic and keep technical words in English.
8. If you are not sure, say "I'm not sure" and say how to check.

## Never do these

1. **Never change a file that belongs to someone else** (see the table). Suggest a message to the owner instead.
2. **Never commit, push, merge, tag or delete anything unless the student asks for that exact action.** Show `git status` and the changes first.
3. **Never push to `main`, never use `git add .` and never use `--force`.**
4. **Never change a frozen file** or a column name. All three of us must agree first.
5. **Never use the 200 test questions to choose or improve** a prompt, a model or a setting. Only the 50 `choose` questions are for that.
6. **Never let a judge see** the answer key or the name of the model that wrote the answer.
7. **Never invent** a number, a result, a reference, a DOI or a meeting note. If something is missing, write "missing".
8. **Never put these in the repo:** passwords, tokens, student IDs, signatures, phone numbers, model files (`.gguf`) or videos. The repo is public.
9. **Never write report text for us to paste.** You can make an outline, find mistakes, ask questions and fix grammar.
10. **Never give medical advice.** This is a research tool, not a medical device.
11. **Never add an AI as author or contributor.** No `Co-Authored-By` line and no "Generated with" text in commits, pull requests or files, even if your tool adds it by default. AI help is written in the "AI use" tab instead (see "Log your help").

## Who owns which file

| File or folder | Owner |
|---|---|
| `README.md`, `AGENTS.md`, `.gitignore`, `LICENSE` | Fawaz |
| `data/`, `prompts/`, `docs/decisions.md`, `poster/` | Fawaz |
| `docs/minutes.md` | Taimaa |
| `notebooks/01_data.ipynb`, `notebooks/03_answers.ipynb` | Fawaz |
| `results/*/answers_*.csv`, `report/` (except the files that this table gives to others) | Fawaz |
| `report/latex/sections/`, `report/latex/refs/` | One owner for each file. The first line of the file says who. |
| `requirements.txt`, `src/llm.py`, `src/models.json` | Taimaa |
| `notebooks/02_models.ipynb`, `notebooks/04_judges.ipynb` | Taimaa |
| `results/*/verdicts_*.csv`, `report/figures/` | Taimaa |
| `src/measures.py`, `notebooks/05_results.ipynb` | Abdalrahman |
| `results/*/marked.csv`, `results/choose/answer_models.csv`, `results/choose/choose_table.csv` | Abdalrahman |
| `results/test/measures*.csv`, `results/figures/` | Abdalrahman |

**Frozen files**

- `data/raw/`: never edited.
- `data/questions.csv`: after 31 December 2026, 18:00. This is the new version, chosen from the full official sets.
- `prompts/answer.txt`, `prompts/judge_1.txt`, `prompts/judge_2.txt`: from now on. They are already used.
- `prompts/judge_final.txt`, `src/models.json` and the list of final judges: after 1 January 2027, 21:00.

## Files and columns

| File | Rows | Columns, in this order |
|---|---|---|
| `data/questions.csv` | 250 | `id, source, question, text, choices, answer, set, orig_id` |
| `answers_*.csv`, one for each answer model | 50 or 200 | `answer_id, id, writer, explanation, final_choice, answer_text, seconds` |
| `marked.csv` | 150 or 400 | `answer_id, id, source, writer, final_choice, answer, is_right` |
| `verdicts_*.csv`, one for each judge | 200 or 400 | `answer_id, judge, prompt, verdict, confidence, reason, seconds` |

- `id`: `M001` to `M125` (MedQA), `P001` to `P125` (PubMedQA). Numbers 001 to 025 are for choosing.
- `source`: `medqa` or `pubmedqa`. `set`: `choose` (50) or `test` (200).
- `choices`: JSON text. MedQA has A to D. PubMedQA is always A yes, B no, C maybe.
- `answer_id`: `id` + `_` + answer model, for example `M001_granite`.
- `writer` and `judge`: `granite`, `qwen`, `ling` or `muse`, lowercase.
- `verdict`: exactly `Correct` or `Incorrect`. Empty if the judge gave none.
- `confidence`: 0 to 100, how sure the judge is of its own verdict.
- An empty answer counts as wrong. Count empty answers, and never fix one by hand.
- Read every CSV with `pd.read_csv(path, keep_default_na=False)`. Then turn `confidence` and `seconds` into numbers with `pd.to_numeric(..., errors="coerce")`.

## Fixed settings

- Dataset: MedQA is chosen at random with seed 42 from the full official sets: 25 of 1,272 (validation) and 100 of 1,273 (test). PubMedQA: 25 from outside the official test and 100 from the official test, with the same mix of yes, no and maybe.
- Answer models: Granite 4.2 8B, Qwen3.5 9B and Ling 3.0 Tiny answer the 50 choosing questions. The two that pass our rule answer the 200 test questions. We expect Qwen and Ling.
- Judges: Muse Glimmer 1.5 30B, Granite, Qwen and Ling are tested on the choosing set. The best 3 by balanced score become the judges. Muse must also pass its three rules. We add no other models.
- All models are 4-bit files.
- Program: llama.cpp, build 13499, on Colab or Kaggle. Exact files and flags are in `src/models.json`.
- Temperature 0, seed 42. Answer models: reasoning off, 400 tokens. Judges: short reasoning, limit 1,024 tokens, 1,600 tokens in total.
- Output is forced with a JSON schema. Judges give `reason`, `verdict`, `confidence`, in this order.
- Always start with 3 rows, read them, then run all. Save every 20 rows and skip rows that are already done. Before a new run with new questions, rename the old result folder in Google Drive, or the code keeps the old rows.

## How we measure

- **Accuracy:** right verdicts / all verdicts. Never report it alone: a judge that always says "Correct" can look good.
- **Mistakes caught:** wrong answers marked Incorrect / all wrong answers.
- **Good answers rejected:** right answers marked Incorrect / all right answers.
- **Balanced score:** (mistakes caught + 100% - good answers rejected) / 2. We choose prompts and judges with this.
- **Vote:** the verdict of at least 2 of 3 judges.
- **Empty verdicts:** count and report them. An empty verdict counts as a mistake of that judge and is left out of ECE. For the vote, use the other two if they agree. If they don't, the vote counts as wrong.
- **ECE:** 10 confidence groups, 0 to 9 up to 90 to 100.
- **95% range:** bootstrap, 1,000 rounds, seed 42. Pick question ids, not answers, and keep both answers of a picked question.
- The order for choosing: first the answer models, then the prompt (higher average balanced score), then the best 3 judges with that prompt.
- The best single judge is chosen on the 50 questions, before we see the test results.

## Git

1. `git checkout main`, then `git pull`.
2. `git checkout -b name/work`, for example `fawaz/data` or `abd/measures`.
3. Change only your own files. Run `git status`.
4. `git add` each file by name. Commit message: `area: what changed`, for example `data: new 250 questions`.
5. `git push -u origin name/work`, then open a pull request into `main`.
6. Checkers: Abdalrahman checks Fawaz, Fawaz checks Taimaa, Taimaa checks Abdalrahman.
7. Merge with **Create a merge commit**, so every commit stays visible. Then delete the branch.
8. If there is a conflict, stop. The owner of the file decides.

## Code style

- Python and pandas. Small functions with clear names. Simple code is better than clever code.
- A short comment says why, not what. No new package unless it is in `requirements.txt`.
- No hidden errors: don't use an empty `except`. Print how many rows were read, changed and saved.

## Before you say "done"

- Only the student's own files changed.
- Row counts and column names match this file.
- Checks ran, and you showed the real output. Don't say a check passed if you didn't run it.
- The student can explain the change in their own words.

## Log your help

The report must list every AI tool we used. At the end of a chat, give the student one line for the "AI use" tab in our Google Sheet:

`date | who | AI tool | used for | how the output was checked`
