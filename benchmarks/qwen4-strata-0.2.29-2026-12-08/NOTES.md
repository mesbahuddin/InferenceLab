# Strata 0.2.29 / engine 0.1.77: DFlash2, GSQ and the RAM rule (2026-12-08)

RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5 (2 x 16 GB, 6600). Qwen4-35B-A3B, int8 K/V, 128K context,
model-card sampling (temperature 1.0, top_p 0.95, top_k 20). Desktop apps hold ~1.0-1.5 GB of VRAM.

## What was tested

| Case | Engine | Server | Model | Drafter |
|---|---|---|---|---|
| s074-iq4xs-mtp | 0.1.74 | 0.2.26 | UD-IQ4_XS | MTP (1207) |
| s077-iq4xs-mtp | 0.1.77 | 0.2.29 | UD-IQ4_XS | MTP (1207) |
| s077-iq4xs-df2 | 0.1.77 | 0.2.29 | UD-IQ4_XS | DFlash2 |
| s077-gsq-mtp | 0.1.77 | 0.2.29 | GSQ-RCO IQ3_XXS (8 Dec part 1) | MTP (1207, the UD-IQ4_XS one) |
| s077-gsq-df2 | 0.1.77 | 0.2.29 | GSQ-RCO IQ3_XXS | DFlash2 |
| s077-iq4xs-mtp-ram0 | 0.1.77 | 0.2.29 | UD-IQ4_XS | MTP (1207), `STRATA_RAM_KEEP_GIB=0` |

The engine-only round (`engines-run1-server0.2.26.jsonl`) started 0.1.77 with the 0.2.26 server. That server strips
`--draft` flags when `"drafting"` is off, so its "df2" cases ran MTP only; they are kept as a second MTP sample.

## DFlash2 setup

- Packs (`models/qwen4/dflash2/`): `qwen4-35b-a3b-dflash2.q4_0.pack` and `...q4_0-selq4.pack` (with its `.ok`), built by
  the release's `tools/dflash2_pack.py` from RadixArk's drafter.
- 0.2.29 knows Qwen4 DFlash2 only when the pack sits in `<data_dir>/dflash2/` (data_dir = two levels above `--pack`).
  Then it uses the release settings: window 6, `--draft-conf 0.35`, `--draft-tap block-input`, the Q4_0 + selq4 pack,
  and a draft vocabulary picked by the computer's language (`draft_vocab_arabic.bin` here).
- Naming the pack explicitly in the config takes a generic path with conf 0.7 instead. Don't.
- `check_args.py` prints the engine arguments a config gets, without starting anything (needs jinja2 in the
  Python that runs it; Strata's own Python has it).

## Speed (`sweep.py`: three 1,024-token answers; prompts of ~10.6K and ~29.7K tokens)

Writing, median tok/s of three runs (each case was run twice; both medians shown):

| Case | 0.2.26 server | 0.2.29 server, round 1 | round 2 |
|---|---|---|---|
| s074-iq4xs-mtp | 190.1 | - | - |
| s077-iq4xs-mtp | 195.3 | 177.2 | 181.5 |
| s077-iq4xs-df2 | (MTP: 194.4) | 139.8 (99-211) | 197.3 |
| s077-gsq-mtp | 203.6 | 221.4 | 218.1 |
| s077-gsq-df2 | 216.3 | 221.6 | 230.7 |

Reading: 3,100-3,700 tok/s at ~10.6K and 3,800-4,400 at ~29.7K for every case whose experts were in RAM.

- Engine 0.1.77 vs 0.1.74 with MTP: about the same (+3%, within noise).
- GSQ writes fastest in this test (about 220-230 tok/s): it fits ~7,250-7,530 experts on the GPU against ~5,000.
- DFlash2: +3% on GSQ; erratic on UD-IQ4_XS (one run at 99 tok/s). No clear gain on this card.

## The RAM rule in the 0.2.29 server (the important finding)

On Windows, 0.2.29 passes `STRATA_RAM_KEEP_GIB` to the engine (a fifth of the RAM, 5 to 8 GiB: 7 on this PC). The
engine then loads its pinned expert arena only if that much RAM stays free after it. If not, it keeps only the hottest
experts in RAM and reads the rest from the model files (`terminal/serve/qwen4_kind.py`, `docs/DETAILS.md`).

- The UD-IQ4_XS arena needs 16.25 GiB. With Teams, Outlook and Chrome open the PC had ~16-18 GB available, so the
  first Pi run (`s077-iq4xs-mtp`) fell back to file reads. In Task Manager terms: 22.6 GB private but a 6.2 GB
  working set, 8,000-28,000 page faults a second.
- Short tests barely show it (writing 177 tok/s). Long sessions do: replies over 20K tokens ran at **92 tok/s**
  against 193-224 in every earlier MTP run, and prompts read at ~800-1,400 tok/s. The run was stopped after 24 tasks
  (20 passed); its rows in `../qwen4-pi-2026-12-05/results.jsonl` are partial and not comparable.
- `STRATA_RAM_KEEP_GIB=0` alone was not enough with the apps open: the arena was 0.34 GiB short and the engine read
  from the file anyway (reading 735 tok/s, `sweep-ram0.log`, `logs/s077-iq4xs-mtp-ram0.try1.engine.log`).
- With the rule off **and** the apps closed the arena loaded: writing 184 tok/s, reading 3,658 / 4,370 tok/s, load
  23 s instead of 70 s (`sweep-ram0-try2.log`). During the Pi run 1.6-5.7 GB stayed free.
- GSQ (experts ~15 GB) loaded its arena with the rule on and was not affected.

Use on this PC: `"env": {"STRATA_RAM_KEEP_GIB": "0"}` in the run config for UD-IQ4_XS and close large apps, or add RAM
(48 GB or more lets the default rule work with apps open).

0.2.29 also raises `--vram-reserve-mib` to 1280 on Windows (configs say 512): ~5,000-5,100 experts on the GPU
instead of ~5,500 on 7 Dec. Hit rates stayed at 95-97% on long replies.

## Pi (50 tasks: 16 LiveCodeBench, 22 embedded C, 12 repo; 30-minute limit per task)

| Run | Passed | lcb | emb | repo | Time | Output tokens | Long-reply speed |
|---|---|---|---|---|---|---|---|
| strata-mtp (5 Dec, 0.1.74, old drafter) | **44** | 13 | 20 | 11 | 41.3 min | 419,523 | 224 tok/s |
| strata-mtp-r2 (7 Dec, 0.1.74, old drafter) | 43 | 15 | 16 | 12 | 58.6 min | 465,526 | 200 tok/s |
| s077-gsq-df2 (today) | 38 | 12 | 16 | 10 | 74.2 min | 541,561 | 295 tok/s |
| s077-iq4xs-mtp-ram0 (today) | 40 | 14 | 16 | 10 | 113.5 min | 597,010 | 216 tok/s |

"Long-reply speed" is the mean over replies of 20K+ tokens in the engine log.

- **GSQ: 38/50, same as on 7 Dec.** None of its failures are empty answers, so the empty-answer fix did not change
  the score. It writes ~25% more tokens than UD-IQ4_XS on 5 Dec, so its faster writing doesn't make it finish sooner.
- **UD-IQ4_XS + MTP on 0.1.77/0.2.29: 40/50**, below 44 and 43. The two earlier runs themselves differ on 9 tasks,
  so 3-4 points is within run-to-run noise at temperature 1.0; one run per setup can't separate them. The new
  failures are spread out (hardfault-null x2, dcache-dma, freertos-bugs#1, cobs#0, lcb-3717). s2-dma-uart fails in
  every run.
- **Time is mostly the model testing itself, not the engine.** In the ram0 run, lcb-arc195_a spent ~22 of 24 min
  in its own brute-force loop and `stress.py`; lcb-3717 timed out while its own 100,000-element timing test ran;
  lcb-abc391_d spent ~6 min the same way. The embedded and repo tasks took 4-50 s each.
- Both 0.2.29 runs hit the 24,576-token thinking cap more often (7 and 10 replies) than the 5 and 7 Dec runs (1-3);
  the cap itself is the same in both servers. Not enough runs to say whether that is the server or chance.

## Files

- `configs/`: the six configs above. `sweep.py` uses the 0.2.29 server for configs whose cwd is the 0.2.29 source.
- `engines.jsonl` (0.2.29 server; includes both ram0 attempts), `engines-run1-server0.2.26.jsonl` (0.2.26 server).
- `sweep.log`, `sweep-run1-server0.2.26.log`, `sweep-ram0.log`, `sweep-ram0-try2.log`; engine logs in `logs/`.
- `gsq_prep.py` / `gsq_prep.log`: the GSQ trunk, pack and configs from the 8 Dec part 1.
- Pi: `../qwen4-pi-2026-12-05/run-s077-20261208.log` (GSQ + the stopped run) and `run-s077-ram0-20261208.log`.
