"""Render the profile panels from GitHub's API using authenticated gh."""
import json
import subprocess
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from panels import sections, animate_grid, skyline, leetcode
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
PROFILE = json.loads((ROOT / "profile.json").read_text())
USER = PROFILE["username"]
WHITE, GREY, GREEN = "#edf3fa", "#acbac8", "#50e689"
PROJECTS = [
    ("digivault-BFB", "digivault", "Verifies digital evidence and\nredacts sensitive case details.", [
        "011111110","010000010","010111010","010101010","010111010","010010010","011111110","010000010"]),
    ("Engram", "engram", "Gives AI agents local memory\nwith citations for each answer.", [
        "000111000","001000100","111000111","001000100","000111000","001000100","111000111","001000100","000111000"]),
    ("HELP_me_BUNK", "attendance", "Shows how many classes to attend\nto reach a target in each subject.", [
        "001000100","111111111","100000001","111111111","100000101","100101001","100010001","100000001","111111111"]),
    ("Wethrfork", "weather", "Forecasts India’s monsoon ten days\nahead and models alternate scenarios.", [
        "000111000","001000100","011000110","100000001","011111110","000000000","001010100","010101000"]),
]


def panel(height, width=960, background=True):
    im = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(im)
    if background:
        draw.rounded_rectangle((0, 0, width-1, height-1), 14, "#1c222a", "#313944", 2)
    return im, draw


def label(draw, x, y, text, size=20, color=WHITE, style="Mono"):
    font = ImageFont.truetype(f"DejaVuSans{style}.ttf", size)
    box = draw.multiline_textbbox((x, y), text, font, spacing=6)
    if box[2] > draw._image.width or box[3] > draw._image.height:
        raise ValueError(text)
    draw.multiline_text((x, y), text, color, font, spacing=6)


def render():
    query = """query($login:String!) { user(login:$login) {
      avatarUrl(size:128) followers {totalCount}
      repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER) {
        totalCount nodes {name isFork stargazerCount primaryLanguage {name}}
      }
      contributionsCollection {
        totalCommitContributions totalPullRequestContributions
        contributionCalendar {totalContributions weeks {contributionDays {contributionCount contributionLevel}}}
      }
    }}"""
    raw = subprocess.check_output(["gh","api","graphql","-f","query="+query,"-f","login="+USER])
    user = json.loads(raw)["data"]["user"]
    repos = {r["name"]: r for r in user["repositories"]["nodes"]}
    stars = sum(r["stargazerCount"] for r in repos.values() if not r["isFork"])
    stats = user["contributionsCollection"]
    calendar = stats["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    streak = best = 0
    for count in days if days[-1] else days[:-1]:
        streak = streak + 1 if count else 0
        best = max(best, streak)

    im, d = panel(238)
    label(d, 36, 26, "> ABOUT", 21, GREEN)
    label(d, 36, 60, "Hardik Singh", 34, WHITE, "-Bold")
    label(d, 36, 115, "I build full-stack apps and AI tools, from memory for AI agents\nto monsoon forecasts for India.", 21, WHITE, "")
    label(d, 36, 188, f'{user["followers"]["totalCount"]} followers · {user["repositories"]["totalCount"]} public repositories · {stars} stars', 17, GREY)
    with urlopen(user["avatarUrl"], timeout=15) as response:
        avatar = Image.open(BytesIO(response.read())).convert("RGB")
    d.rectangle((778,49,917,188), outline=WHITE, width=3)
    im.paste(avatar.resize((48,48)).resize((128,128),Image.Resampling.NEAREST), (784,55))
    im.save(OUT/"about.png")

    im, d = panel(100)
    for i, (value, title) in enumerate([(stats["totalCommitContributions"],"COMMITS"),(stats["totalPullRequestContributions"],"PULL REQUESTS"),(stars,"STARS"),(str(best)+"d","BEST STREAK")]):
        label(d, 32+i*236, 8, f"{value:,}" if isinstance(value,int) else value, 40, WHITE, "Mono-Bold")
        label(d, 32+i*236, 60, title, 19, GREY)
    im.save(OUT/"stats.png")

    im, d = panel(50, background=False)
    label(d, 0, 7, "> PROJECTS", 28, GREEN, "Mono-Bold")
    for x in range(197,959,16):
        d.line((x,25,x+7,25), "#39434e", 2)
    im.save(OUT/"projects.png")
    for name, slug, description, pixels in PROJECTS:
        repo = repos[name]
        lang = repo["primaryLanguage"]["name"]
        ink, bg = ("#ffe46b","#5b5226") if lang == "JavaScript" else ("#69baff","#1e3a52")
        im, d = panel(184, 470)
        d.rounded_rectangle((16,38,123,145), 9, bg)
        for y, row in enumerate(pixels):
            for x, bit in enumerate(row):
                if bit == "1":
                    d.rectangle((29+x*9,51+y*9,37+x*9,59+y*9), ink)
        label(d, 142, 22, name, 23, WHITE, "Mono-Bold")
        label(d, 142, 65, description, 16, GREY, "")
        label(d, 142, 140, f'{repo["stargazerCount"]} stars', 18, GREEN)
        label(d, 449-len(lang)*11, 140, lang, 18, ink)
        im.save(OUT/f"{slug}.png")

    im, d = panel(260)
    label(d, 36, 26, "> ACTIVITY", 21, GREEN)
    label(d, 36, 71, f'{calendar["totalContributions"]:,} contributions in the past year', 19)
    colors = dict(zip(["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"],
                      ["#2b343f","#114a32","#167644","#27ae59","#50e689"]))
    for i, week in enumerate(weeks):
        for j, day in enumerate(week["contributionDays"]):
            x, y = 36+i*11, 134+j*11
            d.rectangle((x,y,x+8,y+8), colors[day["contributionLevel"]])
    for y, title, value in [(64,"CURRENT STREAK",streak),(150,"BEST STREAK",best)]:
        label(d, 682, y, title, 17, GREY)
        label(d, 682, y+25, f"{value} day" + ("s" if value != 1 else ""), 26, WHITE, "-Bold")
    im.save(OUT/"activity.png")
    animate_grid(im, weeks, OUT)
    sections(OUT, repos, panel, label, GREEN, WHITE, GREY)
    skyline(OUT)
    if PROFILE.get('leetcode'):
        leetcode(OUT, PROFILE['leetcode'], panel, label, GREEN, WHITE, GREY)


if __name__ == "__main__":
    render()
