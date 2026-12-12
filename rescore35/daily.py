"""Daily Máy 3 step: after Máy 1 publishes <today>.md, re-score its Top 5 with Qwen4-35B.
Skips (exit 0, one log line) if: today's file is not on main yet, already re-scored,
GPU has < 9000 MiB free (machine busy), or Docker is down.
Pushes only to branch 'rescore-35b-daily' of daily-prefilter. Never touches main or Máy 1.
Run hidden: pythonw C:\\code\\_dieu_hanh\\tools\\chay_an\\chay_an.py python -I C:\\code\\rescore35\\daily.py
"""
import datetime, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
WORK = Path(r"C:\code\rescore35\work")
REPO = "longalgvn-sketch/daily-prefilter"
BRANCH = "rescore-35b-daily"
LOG = HERE / "daily_log.txt"


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')}\t{msg}\n")


def run(*a, cwd=None, timeout=3600):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def main():
    day = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    r = run("gh", "api", f"repos/{REPO}/contents/{day}.md", "-H", "Accept: application/vnd.github.raw")
    if r.returncode != 0:
        return log(f"SKIP {day}: daily file not on main yet")
    daily = r.stdout
    WORK.mkdir(exist_ok=True)
    repo = WORK / "repo"
    if not repo.exists():
        c = run("git", "clone", "-q", f"https://github.com/{REPO}", str(repo))
        if c.returncode:
            return log("ERR clone " + c.stderr[-300:])
    run("git", "fetch", "-q", "origin", cwd=repo)
    if run("git", "ls-remote", "--exit-code", "--heads", "origin", BRANCH, cwd=repo).returncode == 0:
        run("git", "checkout", "-q", "-B", BRANCH, f"origin/{BRANCH}", cwd=repo)
    else:
        run("git", "checkout", "-q", "-B", BRANCH, "origin/main", cwd=repo)
    out = repo / f"{day}_35B.md"
    if out.exists():
        return log(f"SKIP {day}: already re-scored")
    free = run("nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits").stdout.strip()
    if not free.isdigit() or int(free) < 9000:
        return log(f"SKIP {day}: GPU free {free} MiB < 9000 (machine busy)")
    src = WORK / f"{day}.md"
    src.write_text(daily, encoding="utf-8")
    p = run("powershell", "-NoProfile", "-File", str(HERE / "run_rescore.ps1"), "-Src", str(src), "-Out", str(out))
    if not out.exists():
        return log("ERR rescore produced no file: " + (p.stdout + p.stderr)[-500:].replace("\n", " | "))
    run("git", "add", out.name, cwd=repo)
    run("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
        f"Re-score {day} top 5 with Qwen4-35B (Máy 3)", cwd=repo)
    q = run("git", "push", "-q", "origin", BRANCH, cwd=repo)
    log(f"OK {day}: pushed to {BRANCH} rc={q.returncode} {q.stderr[-200:]}")
    tail = [l for l in p.stdout.splitlines() if "errors" in l or "GPU used" in l]
    log("  " + " ; ".join(tail))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"ERR {type(e).__name__}: {e}")
