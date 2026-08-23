#!/usr/bin/env python3
"""
هر بار اجرا: با استفاده از فید RSS گوگل‌نیوز، جدیدترین اخبار مربوط به زمان
تحویل شاهین پلاس اتومات (ثبت‌نام ۱۴۰۳) را جمع‌آوری کرده و data/news.json را
به‌روزرسانی می‌کند. با GitHub Actions به‌صورت روزانه اجرا می‌شود.
"""

import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

import feedparser

REPO_ROOT = Path(__file__).resolve().parent.parent
NEWS_JSON = REPO_ROOT / "data" / "news.json"
MAX_ITEMS = 12

QUERY = "شاهین پلاس اتومات تحویل ثبت نام 1403"


def fetch_news():
    url = (
        "https://news.google.com/rss/search?q="
        + QUERY.replace(" ", "+")
        + "&hl=fa&gl=IR&ceid=IR:fa"
    )
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries[:MAX_ITEMS]:
        title = getattr(entry, "title", "").strip()
        link = getattr(entry, "link", "").strip()
        source = ""
        if hasattr(entry, "source") and getattr(entry.source, "title", None):
            source = entry.source.title
        if not title or not link:
            continue
        items.append(
            {
                "title": title,
                "source": source or "گوگل‌نیوز",
                "link": link,
            }
        )
    return items


def dedupe(items):
    seen = set()
    out = []
    for it in items:
        key = it["title"].strip()
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


def build_news():
    items = dedupe(fetch_news())
    tehran_now = datetime.now(timezone(timedelta(hours=3, minutes=30)))
    return {
        "updated_at": tehran_now.strftime("%Y-%m-%d %H:%M") + " (به وقت تهران)",
        "items": items,
    }


def save_news(data):
    NEWS_JSON.parent.mkdir(parents=True, exist_ok=True)
    NEWS_JSON.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main():
    data = build_news()
    if not data["items"]:
        print("هیچ خبری دریافت نشد؛ فایل قبلی دست‌نخورده باقی می‌ماند.")
        return
    save_news(data)
    print(f"{len(data['items'])} خبر ذخیره شد.")


if __name__ == "__main__":
    main()
