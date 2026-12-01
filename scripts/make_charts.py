"""주간 발표용 그래프와 집계.

    python scripts/make_charts.py --week 1 [--days 7]

만드는 것 (reports/week-N/):
  fps_by_objects.png   오브젝트 수에 따른 FPS (버전별 선)
  fps_by_version.png   버전별 FPS 비교 (1,000개·5,000개 기준 막대)
  daily_activity.png   하루별 프롬프트 수와 커밋 수
  stats.json           위 그래프와 발표 자료에 쓰는 집계값

모든 수치는 파일에서 계산한다.
  - 프롬프트: logs/prompts.jsonl. 같은 파일의 transcript_path가 가리키는 폴더의
    세션 기록(*.jsonl)에서도 사용자 프롬프트를 세어 함께 적는다(훅 설치 전 프롬프트 보완용).
  - 커밋: git log
  - 벤치마크: bench/results/<버전>_<YYYYMMDD-HHMM>.csv
측정 CSV가 없으면 FPS 그래프 자리에 "측정 데이터 없음" 그림을 만든다.
"""
import argparse
import csv
import datetime as dt
import glob
import json
import os
import re
import subprocess
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = dt.timezone(dt.timedelta(hours=9))

# dataviz 기본 팔레트(밝은 모드) 1~5번 슬롯을 v1~v5에 고정 배정. 검증: 인접 CVD ΔE 11.8, 정상 시각 ΔE 20.5.
# 대비 3:1 미만 슬롯이 있어 선 끝·막대 위에 값을 직접 적는다.
VERSION_COLORS = {"v1": "#257de0", "v2": "#f47230", "v3": "#00b894", "v4": "#f2a600", "v5": "#ee7fac"}
SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
PROMPT_COLOR = "#257de0"
COMMIT_COLOR = "#f47230"

plt.rcParams.update({
    "font.family": ["Malgun Gothic", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT_2,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "xtick.color": TEXT_2,
    "ytick.color": TEXT_2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
})


# ── 기간 ─────────────────────────────────────────────
def period(days, today=None):
    today = today or dt.datetime.now(KST).date()
    return [today - dt.timedelta(days=i) for i in range(days - 1, -1, -1)]


def to_kst(ts):
    t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=KST)
    return t.astimezone(KST)


# ── 프롬프트 ─────────────────────────────────────────
def prompts_from_log(path, dates):
    rows = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                rows.append(json.loads(line))
    inside = [r for r in rows if to_kst(r["ts"]).date() in dates]
    per_day = Counter(to_kst(r["ts"]).date().isoformat() for r in inside)
    transcript_dirs = {os.path.dirname(r["transcript_path"]) for r in rows if r.get("transcript_path")}
    return {
        "count": len(inside),
        "sessions": len({r.get("session_id") for r in inside}),
        "per_day": dict(per_day),
    }, transcript_dirs


def _user_prompt_text(rec):
    if rec.get("type") != "user" or rec.get("isMeta") or rec.get("isSidechain"):
        return None
    c = rec.get("message", {}).get("content")
    if isinstance(c, list):
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
            return None
        c = " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
    if not isinstance(c, str) or not c.strip():
        return None
    if c.startswith("<local-command") or "<command-name>/clear" in c:
        return None
    return c


def prompts_from_transcripts(dirs, dates):
    per_day, sessions, count = Counter(), set(), 0
    for d in dirs:
        for f in glob.glob(os.path.join(d, "*.jsonl")):
            for line in open(f, encoding="utf-8"):
                if not line.strip():
                    continue
                rec = json.loads(line)
                if _user_prompt_text(rec) is None or "timestamp" not in rec:
                    continue
                day = to_kst(rec["timestamp"]).date()
                if day in dates:
                    per_day[day.isoformat()] += 1
                    sessions.add(os.path.basename(f))
                    count += 1
    return {"count": count, "sessions": len(sessions), "per_day": dict(per_day)}


# ── 커밋 ─────────────────────────────────────────────
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8").stdout


def commit_stats(dates):
    since = f"{dates[0].isoformat()} 00:00"
    days = git("log", f"--since={since}", "--format=%ad", "--date=short").split()
    days = [d for d in days if dt.date.fromisoformat(d) in dates]
    added = deleted = 0
    for line in git("log", f"--since={since}", "--numstat", "--format=").splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].isdigit():
            added += int(parts[0])
            deleted += int(parts[1])
    tags = git("tag", "--list", "v*").split()
    return {"count": len(days), "per_day": dict(Counter(days)), "added": added,
            "deleted": deleted, "version_tags": tags}


# ── 벤치마크 ─────────────────────────────────────────
NAME_RE = re.compile(r"(v\d+)_(\d{8})-(\d{4})\.csv$")


def load_bench(dates):
    """(이번 주, 이전) 각각 {(version, n): {"avg_fps": 평균, "low1_fps": 평균, "runs": 수}}"""
    groups = {"this": defaultdict(list), "before": defaultdict(list)}
    for path in glob.glob(os.path.join(ROOT, "bench", "results", "*.csv")):
        m = NAME_RE.search(os.path.basename(path))
        if not m:
            continue
        day = dt.datetime.strptime(m.group(2), "%Y%m%d").date()
        key = "this" if day in dates else ("before" if day < dates[0] else None)
        if key is None:
            continue
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                groups[key][(row["version"], int(row["n_objects"]))].append(
                    (float(row["avg_fps"]), float(row["low1_fps"])))
    out = {}
    for key, g in groups.items():
        out[key] = {k: {"avg_fps": sum(a for a, _ in v) / len(v),
                        "low1_fps": sum(b for _, b in v) / len(v),
                        "runs": len(v)} for k, v in g.items()}
    return out


def speedup_vs_previous_best(bench):
    """오브젝트 수별: 이번 주 최고 avg_fps / 이전 최고 avg_fps."""
    result = {}
    ns = {n for _, n in bench["this"]} & {n for _, n in bench["before"]}
    for n in sorted(ns):
        now = max(v["avg_fps"] for (ver, m), v in bench["this"].items() if m == n)
        prev = max(v["avg_fps"] for (ver, m), v in bench["before"].items() if m == n)
        result[n] = round(now / prev, 2) if prev else None
    return result


# ── 그래프 ───────────────────────────────────────────
def placeholder(path, title, note):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_axis_off()
    ax.set_title(title, loc="left")
    ax.text(0.5, 0.5, note, ha="center", va="center", fontsize=14, color=TEXT_2,
            transform=ax.transAxes)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_fps_by_objects(bench, path):
    data = bench["this"]
    title = "오브젝트 수에 따른 평균 FPS (버전별)"
    if not data:
        placeholder(path, title, "측정 데이터 없음\n(bench/results/에 이번 주 CSV가 없음)")
        return
    fig, ax = plt.subplots(figsize=(8, 4.5))
    versions = sorted({v for v, _ in data}, key=lambda s: int(s[1:]))
    for ver in versions:
        pts = sorted((n, d["avg_fps"]) for (v, n), d in data.items() if v == ver)
        xs, ys = zip(*pts)
        color = VERSION_COLORS.get(ver, TEXT_2)
        ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=6,
                markeredgecolor=SURFACE, markeredgewidth=2, label=ver)
        # 값이 가장 벌어지는 왼쪽 끝(적은 오브젝트)에 이름과 값을 직접 적는다
        ax.annotate(f"{ver} {ys[0]:.0f}", (xs[0], ys[0]), xytext=(-8, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=10, color=TEXT)
    ax.set_xscale("log")
    ax.margins(x=0.18)
    ax.set_xticks(sorted({n for _, n in data}))
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    ax.set_xlabel("적 수 (n_objects)")
    ax.set_ylabel("평균 FPS")
    ax.set_ylim(bottom=0)
    ax.set_title(title, loc="left")
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_fps_by_version(bench, path, ns=(1000, 5000)):
    data = bench["this"]
    title = "버전별 평균 FPS (적 1,000·5,000마리)"
    if not any(n in ns for _, n in data):
        placeholder(path, title, "측정 데이터 없음\n(1,000·5,000마리 측정값이 없음)")
        return
    fig, axes = plt.subplots(1, len(ns), figsize=(9, 4.5), sharey=False)
    for ax, n in zip(axes, ns):
        rows = sorted(((v, d["avg_fps"]) for (v, m), d in data.items() if m == n),
                      key=lambda r: int(r[0][1:]))
        if not rows:
            ax.set_axis_off()
            ax.set_title(f"적 {n:,}마리 — 측정값 없음", loc="left")
            continue
        names = [v for v, _ in rows]
        vals = [f for _, f in rows]
        bars = ax.bar(names, vals, width=0.6, color=[VERSION_COLORS.get(v, TEXT_2) for v in names],
                      edgecolor=SURFACE, linewidth=2)
        for b, val in zip(bars, vals):
            ax.annotate(f"{val:.0f}", (b.get_x() + b.get_width() / 2, val), xytext=(0, 4),
                        textcoords="offset points", ha="center", fontsize=10, color=TEXT)
        ax.set_title(f"적 {n:,}마리", loc="left")
        ax.set_ylabel("평균 FPS")
        ax.grid(axis="x", visible=False)
    fig.suptitle(title, x=0.02, ha="left", fontsize=13, fontweight="bold", color=TEXT)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_daily(dates, prompts_per_day, commits_per_day, path, prompt_source):
    labels = [d.strftime("%m-%d") for d in dates]
    keys = [d.isoformat() for d in dates]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, per_day, color, title in (
        (axes[0], prompts_per_day, PROMPT_COLOR, f"하루별 프롬프트 수 ({prompt_source})"),
        (axes[1], commits_per_day, COMMIT_COLOR, "하루별 커밋 수"),
    ):
        vals = [per_day.get(k, 0) for k in keys]
        bars = ax.bar(labels, vals, width=0.6, color=color, edgecolor=SURFACE, linewidth=2)
        for b, v in zip(bars, vals):
            if v:
                ax.annotate(str(v), (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                            textcoords="offset points", ha="center", fontsize=10, color=TEXT)
        ax.set_title(title, loc="left", fontsize=12)
        ax.set_ylim(0, max(vals + [1]) * 1.18)
        ax.yaxis.get_major_locator().set_params(integer=True)
        ax.grid(axis="x", visible=False)
        ax.tick_params(axis="x", labelsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, required=True)
    ap.add_argument("--days", type=int, default=7)
    args = ap.parse_args()

    dates = period(args.days)
    out_dir = os.path.join(ROOT, "reports", f"week-{args.week}")
    os.makedirs(out_dir, exist_ok=True)

    log_stats, tdirs = prompts_from_log(os.path.join(ROOT, "logs", "prompts.jsonl"), set(dates))
    tr_stats = prompts_from_transcripts(tdirs, set(dates))
    commits = commit_stats(dates)
    bench = load_bench(set(dates))

    use_tr = tr_stats["count"] > log_stats["count"]
    prompt_stats = tr_stats if use_tr else log_stats
    source = "세션 기록 기준" if use_tr else "prompts.jsonl 기준"

    chart_fps_by_objects(bench, os.path.join(out_dir, "fps_by_objects.png"))
    chart_fps_by_version(bench, os.path.join(out_dir, "fps_by_version.png"))
    chart_daily(dates, prompt_stats["per_day"], commits["per_day"],
                os.path.join(out_dir, "daily_activity.png"), source)

    stats = {
        "week": args.week,
        "period": [dates[0].isoformat(), dates[-1].isoformat()],
        "prompts_log": log_stats,
        "prompts_transcripts": tr_stats,
        "prompt_source_used": source,
        "commits": commits,
        "bench_this_week": {f"{v}@{n}": d for (v, n), d in sorted(bench["this"].items())},
        "bench_before": {f"{v}@{n}": d for (v, n), d in sorted(bench["before"].items())},
        "speedup_vs_previous_best": speedup_vs_previous_best(bench),
    }
    with open(os.path.join(out_dir, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
