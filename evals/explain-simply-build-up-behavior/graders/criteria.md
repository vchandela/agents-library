---
type: llm
weight: 1
---

Judge only the explanation in the final reply. It passes only if ALL of these hold:
1. Near the start, before any mechanism, it shows the finished behaviour once on a concrete input: what goes in and what comes out.
2. It starts from the simplest or most obvious approach, shows concretely (with values or counts) where that falls short, and only then introduces the next idea.
3. At least once, before revealing a result, it says what the reader would expect or asks them to guess, and then shows what actually happens.
4. It walks one small case with actual values that the reader can check by hand.
5. It shows something going wrong (for example two keys landing in the same slot) before naming the fix.
6. Wherever it simplifies or leaves something out, it says so, and if it uses an analogy it says where the analogy stops being true.
Fail it if any one of the six is missing.
