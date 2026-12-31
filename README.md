# Reading Between the Terms

<<<<<<< HEAD
**Privacy policy change detection and summary evaluation**  
CSE 595 | University of Michigan | Group 26  
Sneha Venkat | Cheryl Mattam | Jyotsana Singh

A one-word revision can expand a company's permissions. A long rewrite can preserve the same practice. A fluent summary can drop a deletion deadline or turn a possible transfer into a promise.

- **Q1 — What changed?** Detect substantive revisions, identify the affected practice, and classify whether the revision increases or reduces user protection.
- **Q2 — What survives a summary?** Classify retention and recipient disclosures as specific, vague or absent, then evaluate unsupported claims, omissions and loss of specificity in summaries.
=======
This project studies two questions about privacy policies. **Q1** compares old and new passages to identify substantive changes, their type, and whether they make the policy more or less protective. **Q2** measures how specifically policies describe retention and recipients, then checks whether one-sentence summaries preserve those details.

>>>>>>> d53c5546b3c86374789e915f178d3ecef208298c

We deferred the proposal's third question about cross-document contradictions to concentrate on verified real revisions and two disclosure fields.

## Project paper

The final paper will be linked here once the team supplies the final PDF. The [technical report](docs/Technical_Report.pdf) is available as background. The main tables and figures are in [results/final](results/final/), and follow-up experiments are in [results/m4](results/m4/).

## Choose a workflow

| Goal | Start here | Downloads or model calls |
| --- | --- | --- |
| Explore examples | Run the demo below | None |
| Recalculate evaluation tables | Install `requirements.txt` and run the saved-output notebooks | No LLM calls |
| Retrain or generate new predictions | Install `requirements-models.txt` and use the experiment notebooks | Model downloads and, for generation, local Ollama |

## Try the demo

Requires **Python 3.10+**. No additional packages, API keys or model downloads are needed.

```sh
git clone https://github.com/cbm2001/NLP.git
cd NLP
python demo/app.py
```

Open **http://127.0.0.1:8501** and stop the server with Ctrl+C. Use `python demo/app.py --port 8502` if the port is occupied.

Browse 127 real revisions, compare reference labels with recorded keyword, RoBERTa and Qwen predictions, and inspect 50 source clauses, Qwen summaries and Gemma judgments. The interface displays saved experiment outputs. It does not classify newly entered text.

## Explore the demo

### Q1 — compare policy versions

1. Open **Q1 · What changed?** and choose a practice in **Filter**, or leave all examples visible.
2. Select an example. Compare the focused **Before** and **After** sentences.
3. Read the **Human reference** row and compare it with the keyword, RoBERTa and Qwen predictions. The columns distinguish whether an edit is substantive, which practice changed and its direction.
4. Expand **Read the surrounding passages and annotation notes** to inspect the context used for the reference judgment.

For a useful example, select `real-00126`. A web form replaces an email address for exercising a right. The procedure changes, but the text does not establish which method is easier, so the reference direction is neutral/unclear.

[Open this example locally](http://127.0.0.1:8501/?tab=q1&example=real-00126) after starting the server.

### Q2 — inspect a summary and its review

1. Open **Q2 · What survived the summary?** and filter by retention or recipient.
2. Select a clause and compare the source with the recorded Qwen summary.
3. Compare the human review with the Gemma judge for unsupported claims, omissions and preservation of specificity.

Select `sum-047` for a failure case. The policy says records “would likely be transferred” after a sale or reorganization. The summary says they “will be transferred.” The human reviewer marks an unsupported claim because the summary strengthens the commitment. Gemma misses this problem.

[Open this example locally](http://127.0.0.1:8501/?tab=q2&example=sum-047) after starting the server.

| Label | How to read it |
| --- | --- |
| Substantive | The edit can affect a user's data, rights or choices |
| Practice | Retention, recipient, data collected, purpose, user right, notification, other or none |
| More / less protective | The direction of the change under the annotation rubric |
| Neutral/unclear | No clear overall direction, a mixed effect or insufficient evidence about direction |
| Unsupported claim = yes | The summary adds something the clause does not establish |
| Omission = yes | The summary leaves out an important stated detail |
| Specificity kept = no | A specific source detail was lost or made vague |
| Specificity kept = na | The source was not specific enough to assess preservation |

The interface shows recorded predictions and reference judgments. It has no text-upload or live inference feature. Its RoBERTa examples use the augmented-training seed-42 run; some report tables average three seeds.

## Demo screenshots

### Policy revision comparison

The WeTransfer example shows how replacing an email address with a web form can be substantive even when the direction of protection is unclear. The reference and model predictions appear together for comparison.

![Policy revision demo showing old and new sentences and human, keyword, Qwen and RoBERTa labels](docs/screenshots/q1-policy-revision.png)

### Summary review

The business-transfer example shows a summary changing “would likely be transferred” into “will be transferred.” The human reviewer flags an unsupported claim, while Gemma misses it.

![Summary review demo showing the source clause, Qwen summary and human versus Gemma judgments](docs/screenshots/q2-summary-review.png)

These screenshots were captured in Chrome from an offline copy of the interface populated with the saved experiment data. No new model outputs were generated. To recreate them with a temporary Edge or Chromium profile, run `python scripts/capture_demo.py`; use `--browser` to specify an executable if needed.

## Findings

| Observation | Result |
| --- | --- |
| RoBERTa substantive detection, synthetic → real | Macro-F1 .89 → .68 |
| Keyword rules on real revisions | Macro-F1 .76 |
| Human review of 50 summaries | 21 unsupported claims, 30 omissions |
| Lost specificity among 27 specific sources | 15 summaries |
| Gemma detection | 12/30 omissions, 0/21 unsupported claims, 0/15 specificity losses |

Error categories overlap. These are summary counts. One reviewer completed the summary reference. See [Technical_Report.pdf](docs/Technical_Report.pdf), the notebooks and `results/` for detailed evaluation and follow-ups.

## Set up the experiments

Python 3.10–3.12 is recommended. From the repository root, create an environment.

```sh
python -m venv .venv
```

Activate it in Windows PowerShell.

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS/Linux, use `source .venv/bin/activate`. Then install the analysis dependencies.

```sh
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/check_repo.py
python -m jupyterlab
```

Dependency files specify supported version ranges. They are not a frozen record of the training environment. Hardware and library differences may affect regenerated results.

## Rebuild results from saved outputs

Open these notebooks and select **Run All**. The first cell finds the checkout from either the repository root or the notebook directory.

1. `notebooks/m3b_summary_faithfulness.ipynb` — keep `USE_SAVED_OUTPUTS = True`. Scores saved summaries and judge decisions against the completed reference without calling Ollama.
2. `notebooks/final_results.ipynb` — rebuilds comparison tables and figures from saved predictions. The full consolidated run was verified with 1,000 bootstrap resamples and took about 12 minutes on the development machine. Runtime varies by hardware. Missing model prediction files are skipped.
3. `notebooks/m4a_combine_and_rules.ipynb` — evaluates the combined Q1 system and checks summary terms using saved results.

These notebooks write into their corresponding `results/` folders. Copy those folders first if you want to compare regenerated files with the committed outputs. No new annotation is required for this workflow. The uploaded label CSV is blank, so saved-output mode falls back to the completed reference in `results/m3/faithfulness_gold.csv`.

## Train or regenerate outputs

```sh
python -m pip install -r requirements-models.txt
```

| Notebook | Purpose | Requirements beyond analysis setup |
| --- | --- | --- |
| `m1_baselines.ipynb` | Initial baselines | MiniLM download when embeddings are enabled |
| `m1_baselines_v2.ipynb` | Augmented data and revised features | MiniLM download when embeddings are enabled |
| `m2a_transformer.ipynb` | Q1 RoBERTa and ablations | RoBERTa download; GPU recommended |
| `m2b_llm.ipynb` | Qwen prompting strategies | Ollama and Qwen |
| `m2c_qwen_silver.ipynb` | Relabel silver training examples | Ollama and Qwen |
| `m3a_q2_classifier.ipynb` | Specificity classifier | RoBERTa download; GPU recommended |
| `m3b_summary_faithfulness.ipynb` | Generate summaries and judge decisions | Set `USE_SAVED_OUTPUTS = False`; Qwen and Gemma |
| `m4b_real_cv.ipynb` | Five folds grouped by company | Model dependencies; GPU recommended |
| `m4c_summary_prompt.ipynb` | Compare summary instructions | Ollama and Qwen |

For generation, install [Ollama](https://ollama.com/), start its app or run `ollama serve`, and download the required models.

```sh
ollama pull qwen2.5:7b-instruct
ollama pull gemma2:9b
ollama pull llama3.2:latest
```

Llama generates synthetic edits. Requests go to `http://127.0.0.1:11434`; local Ollama requires no API key. Downloads require internet access and substantial disk and memory. Request caches are excluded from Git and are rebuilt when needed. Prompt variants have automated checks but no new human labels.

The supplied processed data supports the experiments. To reconstruct it, run the `phase0` and `phase1` notebooks in numbered order. Obtain [OPP-115](https://usableprivacy.org/data) separately and put its extracted `sanitized_policies/`, `consolidation/` and `documentation/` directories under `OPP-115/`. Real histories come from [Open Terms Archive](https://github.com/OpenTermsArchive/contrib-versions). The retention supplement is under `mendeley/`. Sheet export steps require Google Colab authentication and appropriate Drive access. Recreating verified reference labels requires human review.

Paths default to this checkout. Set `CSE595_BASE_DIR` before starting Jupyter to use a different data root. For Colab, clone/upload the repository and run from its root, or set that variable accordingly. Historical one-time utilities such as `src/build_gold.py` require their original workbook inputs and are unnecessary for scoring saved results.

## Repository guide

| Path | Contents |
| --- | --- |
| `docs/` | Proposal, technical report and project status |
| `demo/` | Local explorer for saved examples |
| `src/` | Rules, features, scoring, preparation and Ollama clients |
| `notebooks/` | Preparation, baseline, model and follow-up experiments |
| `processed/q1/` | Synthetic splits, silver training and verified tests |
| `processed/q2/` | Specificity splits and summary clauses |
| `labeling/` | Annotation sheets and review templates |
| `results/m1`, `m1_v2`, `m2` | Q1 comparisons and predictions |
| `results/m3` | Q2 classifiers, summaries, judgments and human scoring |
| `results/m4` | Combined system, company folds and prompt follow-ups |
| `results/final` | Consolidated tables and figures |
| [guidelines.md](guidelines.md) | Label definitions and pilot rulings |

Versioned CSVs are retained because experiments use different training sets. Raw sources, weights, request caches, notebook checkpoints and historical working copies are excluded. Notebook outputs remain as experiment records.

## Data and interpretation

OPP-115 is split by policy. The real test contains 127 verified pairs from 17 services grouped into 16 companies. Follow-up cross-validation keeps companies together. Small samples, related passages and the single Q2 reviewer limit generalization. Follow-ups were designed after inspecting initial results. Labels describe textual commitments under our rubric. Consult upstream sources for data provenance and reuse terms; this repository assigns no new licensing terms to their materials.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `python` is unavailable | Install Python 3.10 or later and reopen the terminal. On Windows, `py` may be the available launcher. |
| Port 8501 is occupied | Run `python demo/app.py --port 8502`, then open port 8502. Local example links above use port 8501. |
| Missing data file | Keep `demo/`, `processed/` and `results/` together in the checkout. Run `python scripts/check_repo.py` to check the required records. |
| `ModuleNotFoundError` in a notebook | Activate the environment and install the matching requirements file. Select that environment as the notebook kernel. |
| Jupyter uses a different environment | In the activated environment run `python -m ipykernel install --user --name reading-between-the-terms`, then select that kernel. |
| Cannot connect to Ollama | Start Ollama and use `ollama list` to check that the notebook's model is installed. Saved-output evaluation does not require Ollama. |
| Summary annotation template is blank | Keep saved-output mode enabled to use the completed frozen reference. Do not replace it with the empty template. |

## Reproducibility and credits

The final consolidated run completed all cells and regenerated 75 score rows, 81 paired comparisons and three figures. `scripts/check_repo.py` also checks source syntax and the joins used by the demo. A successful scoring run reuses saved predictions; training the models again is a separate workflow.

The project combines OPP-115, the retention annotation supplement and Open Terms Archive histories. Source data retain their upstream reuse terms. See the technical report and [annotation guidelines](guidelines.md) for methods and label definitions. Team members shared modeling, follow-up experiments, analysis and writing.
