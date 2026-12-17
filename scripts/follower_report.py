"""フォロワー動向レポート（X・Instagram）。

data/account_stats.jsonl（analytics ワークフローが毎日記録）と data/posted.jsonl・data/post_metrics.json から、
フォロワー数の推移と、その期間に出した投稿を Markdown で出力する。

使い方: python scripts/follower_report.py [--days 7]
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_stats():
    rows = []
    for line in (ROOT / "data/account_stats.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        rows.append((datetime.fromisoformat(d["at"]),
                     (d.get("x") or {}).get("followers_count"),
                     (d.get("instagram") or {}).get("followers_count")))
    rows = [r for r in rows if r[1] is not None and r[2] is not None]
    rows.sort()
    return rows


def at_or_before(rows, t):
    best = None
    for r in rows:
        if r[0] <= t:
            best = r
    return best or rows[0]


def fmt(d):
    if d is None:
        return "―"
    return f"+{d}" if d > 0 else (f"{d}" if d < 0 else "±0")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    rows = load_stats()
    now = rows[-1]
    t = now[0]
    out = [f"# フォロワー動向レポート（{t:%Y/%m/%d %H:%M} 時点）", ""]
    out += ["| | X | Instagram |", "|---|---|---|", f"| 現在 | {now[1]} | {now[2]} |"]
    for label, delta in [("前日比", 1), ("7日前比", 7), ("30日前比", 30)]:
        p = at_or_before(rows, t - timedelta(days=delta))
        out.append(f"| {label}（{p[0]:%m/%d}） | {fmt(now[1] - p[1])} | {fmt(now[2] - p[2])} |")
    first = rows[0]
    out.append(f"| 記録開始比（{first[0]:%m/%d}） | {fmt(now[1] - first[1])} | {fmt(now[2] - first[2])} |")
    out.append("")

    # 日ごとの推移（直近 days 日、1日1行）
    out += [f"## 直近{a.days}日の推移", "", "| 日付 | X | Instagram |", "|---|---|---|"]
    seen = {}
    for r in rows:
        if r[0] >= t - timedelta(days=a.days):
            seen[r[0].date()] = r
    for d, r in sorted(seen.items()):
        out.append(f"| {d:%m/%d} | {r[1]} | {r[2]} |")
    out.append("")

    # 期間中の投稿と X のインプレッション
    since = t - timedelta(days=a.days)
    posted = []
    for line in (ROOT / "data/posted.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        if datetime.fromisoformat(d["posted_at"]) >= since:
            posted.append(d)
    metrics = {}
    mp = ROOT / "data/post_metrics.json"
    if mp.exists():
        metrics = json.loads(mp.read_text())
    xs = [p for p in posted if p.get("platform") == "x"]
    igs = [p for p in posted if p.get("platform") == "instagram"]
    out += [f"## 直近{a.days}日の投稿", "", f"- X：{len(xs)}本　Instagram：{len(igs)}本（自動投稿分。手動で出したリールは含まない）"]
    ranked = []
    for p in xs:
        m = (metrics.get(p["key"]) or {}).get("metrics", {})
        ranked.append((m.get("impression_count") or 0, m.get("like_count") or 0, p))
    ranked.sort(key=lambda r: -r[0])
    if ranked:
        out += ["", "| X投稿（インプレッション順） | インプレッション | いいね |", "|---|---|---|"]
        for imp, like, p in ranked[:5]:
            out.append(f"| {p.get('theme', p['key'])[:40]} | {imp} | {like} |")
    out.append("")
    print("\n".join(out))


if __name__ == "__main__":
    main()
