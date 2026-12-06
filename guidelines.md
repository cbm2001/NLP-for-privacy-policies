# Labeling Guidelines (v0, draft)

CSE 595 Group 26, "Reading Between the Terms". Label values here match `src/config.py`. If the two disagree, fix whichever is wrong in the same commit.

## 1. What you label

| Task | Unit shown to you | What you decide |
|---|---|---|
| Q1 change | One old sentence and one new sentence, with the surrounding paragraph of each version for context | substantive (yes/no), change_type, direction |
| Q2 specificity | One data practice (a statement about sharing or retention, shown as its highlighted span) with its paragraph for context, and a field (retention or recipient) | specific, vague, or absent |
| Q2 faithfulness | One clause and a generated summary of it | unsupported_claim and omission flags |

An empty old sentence means the sentence was added. An empty new sentence means it was removed. Label the change, not the quality of the writing.

## 2. Q1: is the change substantive?

**Rule of thumb: if a user read both versions, would their data, rights, or choices be different?**

| Answer | substantive | change_type | direction |
|---|---|---|---|
| Yes | yes | one of the seven types below (not `none`) | more_protective, less_protective, or neutral_unclear |
| No | no | `none` | `neutral_unclear` |

## 3. Q1 change types

| change_type | Definition | Example (old -> new) |
|---|---|---|
| `retention` | How long data is kept, or when it is deleted. | "We keep logs for 90 days." -> "We keep logs for as long as necessary." |
| `recipient` | Who receives or can access the data (third parties, affiliates, the public). | "We share data with service providers." -> "We share data with service providers and advertising partners." |
| `data_collected` | Which kinds of personal data are collected. | "We collect your name and email." -> "We collect your name, email, and precise location." |
| `purpose` | Why the data is collected or used. | "We use your data to provide the service." -> "We use your data to provide the service and for marketing." |
| `user_right` | What the user can do: opt out, access, correct, delete, or control their data. | "You can opt out of marketing emails at any time." -> (sentence removed) |
| `notification` | Whether and how users are told about policy changes or data events. | "We will notify you by email of changes." -> "We may update this policy at any time." |
| `other` | A substantive change that fits none of the types above. | "Disputes go to court." -> "Disputes go to binding arbitration." |
| `none` | No change to the user's data, rights, or choices. | "We utilize cookies." -> "We use cookies." |

## 4. Q1 direction

| direction | Definition | Example |
|---|---|---|
| `more_protective` | The new version gives the user more privacy, control, or notice than the old one. | Retention cut from "indefinitely" to "12 months". |
| `less_protective` | The new version gives the user less privacy, control, or notice than the old one. | A new recipient is added; an opt-out is removed. |
| `neutral_unclear` | The change is substantive but neither better nor worse for the user, or the effect is mixed or unclear. Always used with `none`. | Data moves from one named processor to another named processor. |

## 5. Edge-case rulings

| Situation | Ruling |
|---|---|
| Only a date or a company name changed | `none` |
| Formatting, typo, or link fix | `none` |
| Sentence moved, same meaning | `none` |
| Added "such as" examples | `none`, unless a new data type or recipient appears; then `data_collected` or `recipient` |
| Two changes in one pair | Label the one that matters most to users. Name the other in `notes`. |
| "may" became "will", or "will" became "may" | Substantive. Pick the type by what the verb governs. |
| Not sure | Give your best label, set `unsure = yes`, and explain in `notes`. |

## 6. Q2 specificity

### Unit

The Q2 unit is one **data practice**: one statement about sharing (recipient) or retention, as annotated in OPP-115. The statement's highlighted span is shown with its paragraph for context. Label the practice, not the paragraph. A paragraph that describes several practices gives several rows, each labeled on its own. There is one row per (policy, paragraph, field, value): when annotators highlighted the same statement with different spans, the longest span is kept.

### Labels

| Label | Retention | Recipient |
|---|---|---|
| `specific` | A concrete period or rule a user could check: "30 days", "until you delete your account", or an explicit "indefinitely". | Named recipients or a definite audience: "Google Analytics", "our payment processor Stripe", "the public", "other users of the service". |
| `vague` | A period that cannot be checked: "as long as necessary", "for a limited time", "as required by law", or retention mentioned without a period. | Unnamed or open categories: "third parties", "trusted partners", "service providers", "our affiliates", "others". |
| `absent` | The policy never says how long data is kept. | The policy never says who receives data. |

`absent` is a policy-level label: one row per policy and field, set when no segment of the policy carries that field. A segment is never labeled `absent`.

### OPP-115 value mapping

| OPP-115 attribute | Raw value | Label |
|---|---|---|
| Retention Period | Stated Period | specific |
| Retention Period | Indefinitely | specific |
| Retention Period | Limited | vague |
| Retention Period | Unspecified | vague |
| Retention Period | Other | review |
| Third Party Entity | Named third party | specific |
| Third Party Entity | Unnamed third party | vague |
| Third Party Entity | Unspecified | vague |
| Third Party Entity | Other part of company/affiliate | vague |
| Third Party Entity | Public | specific |
| Third Party Entity | Other users | specific |
| Third Party Entity | Other | review |

`review` rows are read by a person and set to `specific`, `vague`, or `drop` (the practice is not about this field) using the label table above.

### Faithfulness labels (summary check)

| Label | Definition | Example |
|---|---|---|
| `unsupported_claim` | The summary states something the clause does not say or imply. | Clause: "We share data with partners." Summary: "Data is shared only with named partners." |
| `omission` | The summary leaves out a retention period, recipient, or user right the clause states. | Clause names a 30-day retention period; the summary does not mention retention. |

A summary can carry both labels, one, or neither.

## 7. Process rules

| Rule | Detail |
|---|---|
| AI pre-labels, human decides | An LLM fills the labels first. The human checks every row and fixes what is wrong. A row counts as verified only when `labeler` is filled. |
| Blind double-labeling | In a double-label sheet, never look at the AI labels or the other person's labels before you finish. |
| Agreement | 20% of every gold set is double-labeled. Report Cohen's kappa for change_type and direction (Q1) and label (Q2). |
| Disagreements | After kappa is computed, the two labelers discuss each disagreement and record the final label. Recurring disagreements become new rows in section 5. |
| Sheet columns | `pair_id \| old \| new \| substantive \| change_type \| direction \| unsure \| notes \| labeler` |
| Extra columns | Read-only context columns (for example `old_context`, `new_context`, `source_url`) may follow `labeler`. Never edit them. |
| Labeler name | Use your first name, the same spelling every time. |

## 8. Version log

| Version | Status | Change |
|---|---|---|
| v0 | Draft | First version, written before labeling. |
| v0.1 | Draft | Q2 unit changed from one paragraph to one data practice. Recipient mapping: Public and Other users are specific; Other part of company/affiliate is vague; Other stays review. |
| v0.2 | Draft | Q2 near-duplicate spans collapsed: one row per (policy, paragraph, field, value), longest span kept. |
| v1 | Frozen after the 20-item pilot | Rulings added or changed from pilot disagreements. No changes after v1 is frozen; all gold labeling uses v1. |
