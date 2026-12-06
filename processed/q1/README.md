# processed/q1

## Use these for modeling

| File | Rows | Role |
|---|---|---|
| synth_train_v3.csv | 1919 | Train: synth_train_v2 + 400 cosmetic pairs (src/augment.py) |
| real_silver_train_v3.csv | 468 | Train: silver with 72 small edits relabeled none (src/augment.py) |
| synth_dev_v2.csv | 145 | Dev |
| synth_test_gold.csv | 176 | Test (human-checked) |
| real_test_gold.csv | 127 | Test (human-labeled) |

synth_train_v2.csv and real_silver_train_v2.csv are the M1 v1 training files, kept for the before/after comparison.

## Build inputs only (do not use for modeling)

| File | Read by |
|---|---|
| synth_train.csv, synth_dev.csv, synth_test.csv | src/build_v2.py |
| synth_test_v2.csv | src/build_synth_gold.py (via synth_test_check sheet) |
| real_test.csv, real_silver_train.csv | src/clean_ota.py |
| real_test_v2.csv | src/build_gold.py (via real_test_check sheet) |
| real_test_dropped.csv | Output of build_gold.py: pairs dropped during labeling |
| ota_companies_v2.csv | Company, sector and split for each OTA policy |
