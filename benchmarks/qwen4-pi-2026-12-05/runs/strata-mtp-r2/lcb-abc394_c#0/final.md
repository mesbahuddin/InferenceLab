Done. **`solution.py`** implements the procedure efficiently with a stack:

- Append each character; whenever an occurrence of `WA` forms at the end of the stack, replace it with `AC`. Since the new `C` can't start a `WA`, the only new occurrence that can form is the one just created (a `W` before the `A`), so a small inner loop fixes it.
- Leftmost-first order is preserved because all earlier occurrences are already resolved before each new character is processed.

Results:
- All 3 samples pass (`WACWA→ACCAC`, `WWA→ACC`, `WWWWW→WWWWW`).
- Worst case (300,000 `W`s + `A`, requiring 300k replacements) runs in ~0.5s — linear time overall.