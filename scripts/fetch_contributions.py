"""Scrape the public contribution calendar (no token needed) into data/contributions.json."""
import json, os, re, sys, datetime, requests

USER = "JeeshaanBakshi"
html = requests.get(f"https://github.com/users/{USER}/contributions", timeout=30).text
tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html))
days = []
for m in re.finditer(r'<td[^>]*>', html):
    tag = m.group(0)
    d = re.search(r'data-date="([\d-]+)"', tag)
    if not d:
        continue
    lvl = int(re.search(r'data-level="(\d)"', tag).group(1))
    i = re.search(r'id="([^"]+)"', tag)
    n = re.match(r"(\d+) contribution", tips.get(i.group(1), "")) if i else None
    days.append({"date": d.group(1), "level": lvl, "count": int(n.group(1)) if n else 0})
if not days:
    sys.exit("no days parsed")
days.sort(key=lambda x: x["date"])
today = datetime.date.today().isoformat()
past = [x for x in days if x["date"] <= today]
cur = 0
for x in reversed(past):
    if x["count"] > 0: cur += 1
    elif x["date"] != today: break
best = run = 0
for x in past:
    run = run + 1 if x["count"] > 0 else 0
    best = max(best, run)
os.makedirs("data", exist_ok=True)
json.dump({"days": days, "total": sum(x["count"] for x in days),
           "current_streak": cur, "longest_streak": best}, open("data/contributions.json", "w"))
print("days:", len(days), "total:", sum(x["count"] for x in days))
