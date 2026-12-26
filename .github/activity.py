"""Build the profile cards from GitHub's contribution calendar."""
import json
import sys
from datetime import date, timedelta
from cards import gray, lime, orange, purple, rect, save, text, white

data = json.load(sys.stdin)["data"]
stats = data["user"]["contributionsCollection"]
weeks = stats["contributionCalendar"]["weeks"]
days = [d for w in weeks for d in w["contributionDays"]]
dates = [date.fromisoformat(d["date"]) for d in days]
counts = [d["contributionCount"] for d in days]
if len(days) < 365 or any(b-a != timedelta(days=1) for a,b in zip(dates, dates[1:])):
    raise ValueError("Expected a full, consecutive GitHub calendar")

run = best = 0
for n in counts:
    run = run+1 if n else 0
    best = max(best,run)
peak = dates[counts.index(max(counts))]
cards = [
    ("Contributions", f"{sum(counts):,}", "Calendar total", lime),
    ("Active days", sum(map(bool,counts)), f"Across {len(days)} days", purple),
    ("Longest streak", f"{best} days", "Consecutive activity", orange),
    ("Busiest day", max(counts), peak.strftime("%d %b %Y"), lime),
    ("Commits", stats["totalCommitContributions"], "Commit contributions", purple),
    ("Pull requests", stats["totalPullRequestContributions"], "Opened on GitHub", orange),
    ("Repositories", stats["totalRepositoriesWithContributedCommits"], "With commits", lime),
    ("Last 30 days", sum(counts[-30:]), "Contributions", purple),
]
body = [rect(0,0,960,322,"#0b0c10",16),text(22,34,"GITHUB   /   OVERVIEW",16,lime,700),
        text(938,34,f"{dates[0]:%d %b %Y} – {dates[-1]:%d %b %Y}",16,gray,500,"end")]
for i,(label,value,caption,color) in enumerate(cards):
    x,y = 16+235*(i%4), 52+133*(i//4)
    body.extend([rect(x,y,223,121,"#181920",12),text(x+17,y+28,label,18,white,600),
                 text(x+16,y+74,value,37,color,700),text(x+17,y+102,caption,15,gray)])
save("activity",322,body)

body = [rect(0,0,960,290,"#0b0c10",16),text(24,37,"DAILY ACTIVITY",16,lime,700)]
palette = ["#21232b","#3d5233","#638747","#91c659",lime]
for i,c in enumerate(palette):
    body.append(rect(804+i*17,24,13,13,c,3))
body.extend([text(760,36,"Less",14,gray),text(896,36,"More",14,gray)])
for i,label in enumerate(["Mon","Wed","Fri"]):
    body.append(text(23,109+i*32,label,14,gray))
for d,n in zip(dates,counts):
    col = ((d-dates[0]).days+(dates[0].weekday()+1)%7)//7
    x,y = 66+16*col,82+16*((d.weekday()+1)%7)
    if d.day == 1 and col < 52:
        body.append(text(x,68,d.strftime("%b"),14,gray))
    body.append(rect(x,y,13,13,palette[sum(n>=k for k in (1,4,10,20))],3))
body.append(text(24,232,"Contributions per day",16,white,600))
for i,label in enumerate(["0","1–3","4–9","10–19","20+"]):
    body.extend([rect(455+i*98,219,14,14,palette[i],3),text(476+i*98,232,label,15,gray)])
body.append(text(24,268,"Includes private contributions, details hidden. Commit, pull request and repository counts cover visible activity only.",14,gray))
save("calendar",290,body)

body = []
for offset,title,color,values,labels in [
    (0,"LAST 12 WEEKS",purple,[sum(counts[i:i+7]) for i in range(len(counts)-84,len(counts),7)],
     [d.strftime("%d %b") for d in dates[-84::7]]),
    (486,"BY WEEKDAY",lime,[sum(n for d,n in zip(dates,counts) if d.weekday()==i) for i in range(7)],
     ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"])]:
    body.extend([rect(offset,0,474,235,"#0b0c10",16),text(offset+22,35,title,16,color,700)])
    step = 438/len(values)
    for i,n in enumerate(values):
        x = round(offset+18+step*(i+.5))
        h = round(112*n/max(1,max(values)))
        body.extend([rect(x-11,186-h,22,h,color,4),text(x,177-h,n,14,white,600,"middle")])
        if len(values)==7 or i%2==0:
            body.append(text(x,213,labels[i],14,gray,500,"middle"))
save("patterns",235,body)

body = [rect(0,0,960,312,"#0b0c10",16),text(24,36,"PUBLIC PROJECTS",16,lime,700),
        text(934,36,f"Through {dates[-1]:%d %b %Y}",15,gray,500,"end")]
for x,title in [(525,"Commits"),(735,"Merged PRs"),(922,"Releases")]:
    body.append(text(x,78,title,17,gray,500,"end"))
for i,key in enumerate(("audio","metal","clips","desktop")):
    project = data[key]
    y = 110+i*46
    body.extend([rect(21,y-22,918,40,"#181920",8),
                 text(36,y+4,project["name"],18,white,600),
                 text(525,y+4,project["defaultBranchRef"]["target"]["history"]["totalCount"],19,lime,700,"end"),
                 text(735,y+4,project["pullRequests"]["totalCount"],19,purple,700,"end"),
                 text(922,y+4,project["releases"]["totalCount"],19,orange,700,"end")])
body.append(text(24,296,"Totals include all contributors. Commits are counted on each default branch.",14,gray))
save("projects",312,body)
