# QASPER chunking comparison : MIA 5150, Group 12

We compare fixed-size, semantic and LLM-guided (agentic) chunking for retrieval-augmented question answering. The reported experiment uses the same questions, BGE retriever, Qwen reader and context budget across methods.

## Reported results

| Method | Answer F1 (0–100) | Evidence word coverage | Complete evidence recovery |
|---|---:|---:|---:|
| Fixed-size | 47.85 | 77.34% | 62.67% |
| Semantic | 47.50 | 75.20% | 64.00% |
| Agentic | 49.98 | 78.51% | 72.00% |

These results cover 150 matched test questions across 129 papers. Both paired answer-F1 intervals include zero. The pairwise complete-recovery intervals favor agentic chunking; intervals have no multiplicity adjustment. Do not claim a demonstrated answer-quality improvement.

## Reproduce the main table without a GPU or API key

From the repository root, run:

```sh
python3 scripts/reproduce_results.py
```

This standard-library script verifies the 530 saved answers, recomputes answer F1 and the development/test means, checks checkpoints/source spans/prompts, exports the final team-review summary, and identifies the input-count discrepancy. It writes to `reproduced/` and leaves original files unchanged. It verifies the saved context counts and coverage bounds; it does not independently retokenize Qwen contexts or reconstruct gold-evidence coverage from the pinned dataset.

To reproduce the paired bootstrap intervals as well (CPU only):

```sh
python3 -m pip install -r requirements-reproduction.txt
python3 scripts/reproduce_bootstrap.py
```

The original seed is **5150**. Both scripts have been run locally against these exports. No model generation or API calls were performed during this packaging check.

## Files

- `MIA5150_G12_Project_Notebook_Dev.ipynb`: original executed development notebook.
- `MIA5150_G12_Project_Notebook_Test.ipynb`: original executed test notebook.
- `output_protocol_rerun_dev/`: 60 development answers and 20 training controls.
- `output_protocol_rerun_test/`: all 530 answers, including the same 80 development/control answers. **Do not concatenate these two result files**, which would double-count them.
- `review/`: agreed rules, final team ratings, reasons and summary. Original reviewer sheets are retained.
- `documentation/`: recorded environment, source checksums and protocol notes.
- `rerun_notebooks/`: separate, unexecuted copies with stricter actual-input-token and configuration guards. They do not describe the executed experiment.
- `reproduced/`: tables and audit outputs generated from the archived results.

## Shared protocol

Preserve official QASPER splits and archived manifest IDs: 20 development questions, 150 test questions and ten training questions for two controls. Retrieval is **within the question's paper**, ranking all chunks of the selected method and packing a 1,536-Qwen-token budget including labels. It is not a top-five experiment. Contexts remove exact duplicate text, trim the final passage at a word boundary and display passages in source order.

Fixed-size chunks contain at most 256 BGE content tokens, with no overlap and short final chunks retained within each section. BGE CLS/SEP tokens are added separately. Semantic splitting uses neighboring-sentence embeddings, the 80th-percentile distance threshold, a 128-token target and 384-token cap. Claude selects paragraph boundaries without questions, gold answers or evidence. All methods preserve source text and offsets.

Embeddings use normalized `BAAI/bge-base-en-v1.5` vectors and the query prefix `Represent this sentence for searching relevant passages: `. The recorded Chroma collection uses its default metric; unit-normalized vectors give equivalent Euclidean/cosine ordering apart from numerical and approximate-index effects. Qwen2.5-1.5B-Instruct uses one grounded prompt, greedy generation and at most 128 new tokens.

Answer F1 takes the best normalized token-overlap score across released references. Retrieval coverage measures the first annotation's evidence words covered by packed source spans; recovery means 100% coverage. These are separate from official paragraph-evidence F1 and the proposal's preliminary corpus-search Precision@5.

## Rerunning models in Colab

Reading the executed notebooks and reproducing tables needs no API credential. A fresh three-method run needs the pinned Hugging Face assets, an authorized Claude account/credits and a GPU runtime (the saved run used a Tesla T4). No credential is included. Use the `ANTHROPIC_API_KEY` Colab secret; do not paste a key into a cell or commit it.

The notebooks install their own package pins. `documentation/recorded_environment.json` lists the recorded versions and install pins. Source syntax requires Python 3.12 or newer. The supplied metadata does not record the original Python version or a complete dependency lock; a fresh environment has not been validated during packaging.

For the **original executed version**, `OUT` is `output_protocol_rerun/` relative to the notebook runtime's working directory. Development uses `RUN_TEST=False`; test uses `RUN_TEST=True`. A fresh test run requires the completed development folder in that same path. To inspect/resume the supplied experiment, copy one exported folder to `output_protocol_rerun/` first, retaining all subdirectories. For example, before running the original test notebook:

```python
from pathlib import Path
import shutil
assert not Path('output_protocol_rerun').exists(), 'Inspect the existing output folder first.'
shutil.copytree('output_protocol_rerun_test', 'output_protocol_rerun')
```

Use the development export instead when resuming development. Do not merge unrelated configurations or assume a complete test export will generate answers again: matching answer checkpoints are intentionally reused. A resumed run can rewrite summary/timing files, so work from a copy and keep this repository's originals intact.

For **future work with optional stricter guards**, use the two notebooks under `rerun_notebooks/`, which write to `output_protocol_guarded/`. Run/review development first, then use the same directory and runtime for test. Do not restore old checkpoints into that new directory. These copies change the provenance hash and have been syntax-checked only; they have not been run with models/API access. They save actual over-cap responses and stop rather than silently accepting them. Preflight counting still cannot guarantee a request will stay under the actual cap.

## Known deviations and limits

- This is a protocol-correction rerun after original test scores had already been viewed. Matching development/test hashes do not restore an untouched held-out test.
- The manual assessment is a joint team review following prior exposure to ratings and labels, rather than the proposal's independent blind review. No independent agreement statistic is claimed. One matched question is excluded from correctness because its references contain unresolved numerical placeholders; all three support judgments remain.
- Ten training-question controls use different questions from the main test and do not establish bounds on test F1. Public-paper pretraining exposure remains possible.
- Saved corrected-run logs record about 0.480 tracked GPU-hours and estimated Claude usage of USD 2.326666. These are not the team's lifetime totals or billing receipts. They do not independently establish compliance across every earlier run. The team reported using a paid T4 high-RAM runtime instead of the proposal's free runtime.

## Team and tool use

Kevin Patel implemented fixed-size chunking and worked on evaluation, source offsets, budget checks, uncertainty and reporting. Miky Vyas implemented semantic chunking. Marie Annielle Elsa Emilien implemented agentic chunking and ran the experiments. All members reviewed the method, review rules, judgments and final presentation/report.

Claude selected chunk boundaries; Qwen generated evaluated answers. Claude assisted with review preparation, documentation and formatting. The team reviewed and agreed on the final review rules and judgments. The final report's tool-use paragraph should accurately describe the tools used, as required by the course brief.

## Attribution and reuse

Dataset: [QASPER](https://huggingface.co/datasets/allenai/qasper), introduced by [Dasigi et al. (2021)](https://aclanthology.org/2021.naacl-main.365/). Models: [BGE](https://huggingface.co/BAAI/bge-base-en-v1.5), [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), and the Claude model recorded in `run_config.json`. Software includes PyTorch, Transformers, Hugging Face Hub, ChromaDB, NumPy, pandas, Matplotlib and Anthropic's SDK.

Saved passages contain research-paper text. Follow the dataset, underlying papers, model and software license terms; these materials are not relicensed by this repository. No new license for the team's original code has been selected here.
