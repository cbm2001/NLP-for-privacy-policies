# Reading Between the Terms

CSE 595 · Group 26 · Sneha Venkat, Cheryl Mattam, Jyotsana Singh

This project studies two questions about privacy policies. **Q1** compares old and new passages to identify substantive changes, their type, and whether they make the policy more or less protective. **Q2** measures how specifically policies describe retention and recipients, then checks whether one-sentence summaries preserve those details.

Read the [technical report](Technical_Report.pdf) for methods and results or the [project status](Project_Status.pdf) for a shorter overview.

## Where to find things

| Path | Contents |
| --- | --- |
| [guidelines.md](guidelines.md) | Annotation definitions and edge cases |
| [processed/q1](processed/q1/README.md) | Synthetic OPP-115 pairs and real Open Terms Archive pairs, including the verified test sets |
| [processed/q2](processed/q2/) | Specificity labels and the 50 held-out clauses used for summary evaluation |
| [labeling](labeling/) | Human labels and blind checks |
| [notebooks](notebooks/) and [src](src/) | Data preparation, model experiments and shared scoring code |
| [results/final](results/final/) | Q1 comparison tables and figures, plus the Q2 classifier comparison |
| [results/m3](results/m3/) | Q2 classifier scores, saved summaries, judge decisions and human evaluation |

## Reproduce the summary evaluation

1. From the repository root, start Jupyter in a Python environment with Jupyter, pandas, NumPy and scikit-learn installed.
2. Open [m3b_summary_faithfulness.ipynb](notebooks/m3b_summary_faithfulness.ipynb). Keep `USE_SAVED_OUTPUTS = True` and run all cells. This uses the saved Qwen summaries and Gemma decisions, so the evaluation runs offline without an Ollama server or API key.
3. Part 4 reads the [completed human annotations](labeling/summary_check_human_labeler_1.csv) and writes [row-level gold labels](results/m3/faithfulness_gold.csv), [rates by field](results/m3/faithfulness_rates.csv), and [judge performance](results/m3/faithfulness_judge_vs_gold.csv). The second annotation sheet is an unused template. One person labeled all 50 summaries, so human–human agreement is unavailable for this task.

The annotator found unsupported claims in 21/50 summaries, omissions in 30/50, and lost specificity in 15/27 summaries with specific source clauses. Gemma detected 12 of the 30 omissions and missed all 21 unsupported claims and all 15 specificity losses.
