# Q1 results summary (auto-generated)

| System | Real substantive | Real type | Real direction | Synth substantive | Synth type | Synth direction |
|---|---|---|---|---|---|---|
| Majority | 0.34 | 0.08 | 0.17 | 0.40 | 0.06 | 0.14 |
| Keyword rules | 0.76 | 0.30 | 0.41 | 0.70 | 0.47 | 0.57 |
| TF-IDF + LR (v1 data) | 0.54 | 0.33 | 0.33 | 0.86 | 0.70 | 0.73 |
| TF-IDF + LR (v3 data) | 0.63 | 0.32 | 0.38 | 0.85 | 0.69 | 0.70 |
| MiniLM + LR (v1 data) | 0.57 | 0.31 | 0.32 | 0.78 | 0.70 | 0.66 |
| MiniLM + LR (v3 data) | 0.55 | 0.35 | 0.34 | 0.78 | 0.70 | 0.65 |
| RoBERTa (v2 data) | 0.61 | 0.38 | 0.33 | 0.88 | 0.76 | 0.77 |
| RoBERTa (v3 data) | 0.68 | 0.38 | 0.41 | 0.89 | 0.76 | 0.76 |
| RoBERTa (v3 + silver) | 0.62 | 0.29 | 0.34 | 0.88 | 0.76 | 0.73 |
| RoBERTa (v3 + Qwen silver) | 0.60 | 0.32 | 0.36 | 0.87 | 0.76 | 0.76 |
| Rules + Qwen (combined) | 0.76 | 0.47 | 0.42 | 0.70 | 0.62 | 0.63 |
| Qwen2.5-7B (few_shot) | 0.64 | 0.48 | 0.44 | 0.85 | 0.75 | 0.70 |
| LLM silver labeler (llama3.2) | 0.54 | 0.34 | 0.32 | n/a | n/a | n/a |

## Error tags, real test

                               correct  overflag  missed  wrong_type  wrong_direction
Majority                             0        62       0          65                0
Keyword rules                       58        11      19          26               13
TF-IDF + LR (v1 data)               30        42      12          28               15
TF-IDF + LR (v3 data)               43        24      23          25               12
MiniLM + LR (v1 data)               44        24      31          17               11
MiniLM + LR (v3 data)               49        19      37          12               10
RoBERTa (v2 data)                   40        37       9          22               19
RoBERTa (v3 data)                   51        24      16          15               21
RoBERTa (v3 + silver)               36        36       9          35               11
RoBERTa (v3 + Qwen silver)          26        41       5          31               24
Rules + Qwen (combined)             61        11      19          13               23
Qwen2.5-7B (few_shot)               37        39       2          20               29
LLM silver labeler (llama3.2)       29        46       5          30               17

## Significant differences on real test (p < 0.05)

- RoBERTa (v3 data) beats Keyword rules on change_type: +0.15 (p=0.011)
- RoBERTa (v3 data) beats TF-IDF + LR (v3 data) on change_type: +0.13 (p=0.005)
- RoBERTa (v3 data) beats RoBERTa (v2 data) on substantive: +0.07 (p=0.034)
- RoBERTa (v3 data) beats RoBERTa (v2 data) on change_type: +0.07 (p=0.009)
- TF-IDF + LR (v3 data) beats TF-IDF + LR (v1 data) on substantive: +0.09 (p=0.026)
- Keyword rules beats TF-IDF + LR (v3 data) on substantive: +0.13 (p=0.000)
- Qwen2.5-7B (few_shot) beats Keyword rules on change_type: +0.18 (p=0.001)
- Qwen2.5-7B (few_shot) beats LLM silver labeler (llama3.2) on substantive: +0.10 (p=0.017)
- Qwen2.5-7B (few_shot) beats LLM silver labeler (llama3.2) on change_type: +0.14 (p=0.014)
- Qwen2.5-7B (few_shot) beats LLM silver labeler (llama3.2) on direction: +0.13 (p=0.011)
- Rules + Qwen (combined) beats Qwen2.5-7B (few_shot) on substantive: +0.12 (p=0.007)
- Rules + Qwen (combined) beats Keyword rules on change_type: +0.17 (p=0.000)
- Rules + Qwen (combined) beats RoBERTa (v3 data) on substantive: +0.08 (p=0.033)