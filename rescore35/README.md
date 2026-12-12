# rescore35

Re-scores the Top 5 of a daily file with Qwen4-35B-A3B (IQ4_XS GGUF) via llama.cpp server on the GPU machine (Máy 3), GPU use capped around 7.4 GB.
Public pages only. Writes a new `YYYY-MM-DD_35B.md`; does not change the daily files or the 07:00 job on Máy 1.
Run: `powershell -File rescore35\run_rescore.ps1 -Src <daily.md> -Out <out.md>`. To undo: delete this folder and the `*_35B.md` files.

Daily: `daily.py` (skips if today's file is missing, already done, or GPU busy) pushes to branch `rescore-35b-daily` only. Schedule: `dat_lich.ps1` registers hidden task MAY3_rescore35 at 07:45 via chay_an.py; `dat_lich.ps1 -Undo` removes it.
