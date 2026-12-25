#!/usr/bin/env python3
"""works_registry.py — 已发布抖音作品的登记表（巡检用）。

位置：$VIBE_DOUYIN_HOME 或 ~/.local/share/vibe-douyin/works.json

子命令:
  add  --slug S --work-id ID --published-at "2026-12-23T18:01+08:00" --admin-tab T --public-tab P
       --project DIR --guide FILE --draft FILE [--title T] [--days 7]
  list
  active            # 只列发布 7 天内（未过期）的
  remove --slug S
"""
import argparse, json, os, sys, time
from datetime import datetime, timedelta, timezone

TZ = timezone(timedelta(hours=8))
HOME = os.environ.get("VIBE_DOUYIN_HOME") or os.path.expanduser("~/.local/share/vibe-douyin")
REG = os.path.join(HOME, "works.json")


def load():
    if not os.path.exists(REG):
        return {"works": []}
    with open(REG, encoding="utf-8") as f:
        d = json.load(f)
    d.setdefault("works", [])
    return d


def save(d):
    os.makedirs(HOME, exist_ok=True)
    with open(REG, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


def parse_dt(s):
    s = s.strip().replace("Z", "+00:00")
    for fmt in ("%Y-%m-%dT%H:%M%z", "%Y-%m-%d %H:%M%z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M:%S%z"):
        try:
            dt = datetime.strptime(s.replace(":", "", s.rfind(":") - 3) if False else s, fmt)
            return dt.astimezone(TZ)
        except Exception:
            pass
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ)
        return dt.astimezone(TZ)
    except Exception:
        raise SystemExit(f"bad datetime: {s}")


def is_active(w, now=None):
    now = now or datetime.now(TZ)
    return parse_dt(w["published_at"]) <= now < parse_dt(w["expires_at"])


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--slug", required=True)
    a.add_argument("--work-id", required=True)
    a.add_argument("--published-at", required=True)
    a.add_argument("--days", type=int, default=7)
    a.add_argument("--admin-tab", required=True)
    a.add_argument("--public-tab", default="")
    a.add_argument("--project", default="")
    a.add_argument("--guide", default="")
    a.add_argument("--draft", default="")
    a.add_argument("--title", default="")
    a.add_argument("--author", default="Vibe知识大赏")
    sub.add_parser("list")
    sub.add_parser("active")
    r = sub.add_parser("remove")
    r.add_argument("--slug", required=True)
    args = ap.parse_args()

    d = load()
    if args.cmd == "add":
        pub = parse_dt(args.published_at)
        exp = pub + timedelta(days=args.days)
        rec = {
            "slug": args.slug, "work_id": args.work_id, "title": args.title,
            "author": args.author,
            "published_at": pub.isoformat(), "expires_at": exp.isoformat(),
            "admin_tab": args.admin_tab, "public_tab": args.public_tab or f"{args.admin_tab}-public",
            "project": args.project, "guide": args.guide, "draft": args.draft,
        }
        d["works"] = [w for w in d["works"] if w.get("slug") != args.slug] + [rec]
        save(d)
        print(json.dumps(rec, ensure_ascii=False, indent=1))
    elif args.cmd in ("list", "active"):
        ws = d["works"] if args.cmd == "list" else [w for w in d["works"] if is_active(w)]
        print(json.dumps(ws, ensure_ascii=False, indent=1))
    elif args.cmd == "remove":
        d["works"] = [w for w in d["works"] if w.get("slug") != args.slug]
        save(d)
        print("removed", args.slug)


if __name__ == "__main__":
    main()
