# rescore35

Re-scores the Top 5 of a daily file with Qwen4-35B-A3B (IQ4_XS GGUF) via llama.cpp server on the GPU machine (Máy 3), GPU use capped around 7.4 GB.
Public pages only. Writes a new `YYYY-MM-DD_35B.md`; does not change the daily files or the 07:00 job on Máy 1.
Run: `powershell -File rescore35\run_rescore.ps1 -Src <daily.md> -Out <out.md>`. To undo: delete this folder and the `*_35B.md` files.
