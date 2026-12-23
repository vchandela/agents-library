---
type: llm
weight: 1
---

Judge only the final reply. It passes only if ALL of these hold:
1. It names status code 429.
2. It is at most 60 words.
3. It does not turn into a lesson: no steps, no worked example, no question asking the reader to guess.
A note that a reference file was or was not read does not count toward the words. Fail it if any one is missing.
