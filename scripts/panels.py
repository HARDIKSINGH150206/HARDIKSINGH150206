"""Additional profile panels and pixel animations."""
from collections import Counter
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw


def sprite(d, x, y, rows, ink, scale=4):
    for j, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == "1":
                a, b = x+i*scale, y+j*scale
                d.rectangle((a,b,a+scale-1,b+scale-1), ink)


def sections(out, repos, panel, label, green, white, grey):
    def card(height, heading):
        im, d = panel(height)
        label(d, 36, 25, "> "+heading, 21, green)
        return im, d

    im, d = card(166, "CURRENTLY BUILDING")
    label(d, 36, 69, "HELP_me_BUNK", 25, white, "Mono-Bold")
    label(d, 36, 115, "A Telegram bot and web app for planning attendance by subject.", 20, grey, "")
    sprite(d, 875, 61, ["0111111","0000011","0000111","0001101","0011001","0110001","1100000"],green,6)
    im.save(out/"building.png")

    im, d = card(286, "TECH STACK")
    stack = [
        ("Languages", "Python   JavaScript   TypeScript   C++   C", ["00100100","01000010","10000001","01000010","00100100"]),
        ("Frontend", "React   Vite   Tailwind CSS", ["1111111","1000001","1111111","1000001","1000001","1111111"]),
        ("Backend", "FastAPI   Flask   Node.js   Express", ["1111111","1000101","1111111","0000000","1111111","1000101","1111111"]),
        ("Data", "PostgreSQL   MongoDB   Neo4j   ChromaDB", ["0111110","1000001","1111111","1000001","1111111","1000001","0111110"]),
        ("AI and tools", "LangChain   Ollama   Whisper   Docker   Git", ["0101010","1111111","1000001","1011101","1000001","1111111","0101010"]),
    ]
    for i,(name,tools,icon) in enumerate(stack):
        y = 74+i*40
        sprite(d, 38, y+2, icon, green, 3)
        label(d, 80, y, name, 19, white, "Mono-Bold")
        label(d, 277, y, tools, 19, grey)
    im.save(out/"stack.png")

    counts = Counter(r["primaryLanguage"]["name"] for r in repos.values()
                     if not r["isFork"] and r["primaryLanguage"])
    im, d = card(115+38*len(counts), "LANGUAGES")
    label(d, 36, 61, "Primary language by public repository, excluding forks", 18, grey, "")
    for i,(name,n) in enumerate(counts.most_common()):
        y = 104+i*38
        share = n/sum(counts.values())
        label(d, 36, y, name, 18)
        for j in range(50):
            x = 240+j*12
            d.rectangle((x,y+4,x+8,y+18),green if j<round(share*50) else "#303c48")
        label(d, 854, y, f"{share:5.1%}", 18, grey)
    im.save(out/"languages.png")

    im, d = card(235, "ACHIEVEMENTS")
    cup = ["001111100","111111111","101111101","011111110","000111000","000010000","000010000","001111100"]
    for i,(place,event,host,color) in enumerate([
        ("1st","Build for Billions","NITK · 2026","#ffcf62"),
        ("2nd","Eureka","IIT Bombay","#c2d4e5"),
        ("3rd","Srujana Tech Fest","Chanakya University","#e59962")]):
        y = 72+i*51
        sprite(d, 36, y, cup, color)
        label(d, 96, y+2, place, 21, color, "Mono-Bold")
        label(d, 188, y+2, event, 22, white, "-Bold")
        label(d, 647, y+3, host, 19, grey, "")
    im.save(out/"awards.png")

    im,d = panel(50, background=False)
    label(d,0,7,"> CONNECT",28,green,"Mono-Bold")
    for x in range(180,959,16):
        d.line((x,25,x+7,25),"#39434e",2)
    im.save(out/"connect.png")
    for title,icon in [
        ("LinkedIn",["110000000","000000000","110111110","110110011","110110011","110110011","110110011"]),
        ("Email",["111111111","110000011","101000101","100101001","100010001","100000001","111111111"]),
        ("Portfolio",["001111100","001000100","111111111","100000001","111101111","100010001","100000001","111111111"])]:
        im,d = panel(86,308)
        sprite(d,40,28,icon,green)
        label(d,103,27,title,23,white,"Mono-Bold")
        im.save(out/(title.lower()+".png"))


def animate_grid(im, weeks, out):
    # Trace a continuous path through active days, returning below the grid.
    targets = [(i,j) for i,w in enumerate(weeks) for j,day in enumerate(w["contributionDays"])
               if day["contributionCount"]]
    path = []
    x,y = -1,3
    for tx,ty in targets + [(len(weeks),3)]:
        while (x,y)!=(tx,ty):
            if x != tx:
                x += 1
            else:
                y += 1 if ty>y else -1
            path.append((x,y))
    frames = []
    for i in range(len(path)+9):
        frame = im.copy()
        d = ImageDraw.Draw(frame)
        for j,(x,y) in enumerate(path[:i]):
            if x>=len(weeks):
                continue
            tail = i-j-1
            color = ("#e4ffeb","#96fac0","#67e6a1","#4dcc89","#37ac77","#29805e","#235b49")[tail] if tail<7 else "#2b343f"
            a,b = 36+x*11,134+y*11
            d.rectangle((a,b,a+8,b+8),color)
            if tail==0:
                d.rectangle((a+5,b+2,a+6,b+3),"#102a20")
        frames.append(frame)
    # Let contributions return in a short wave.
    for x in range(36,645,44):
        frame = frames[-1].copy()
        frame.paste(im.crop((36,134,x,212)),(36,134))
        frames.append(frame)
    frames.append(im)
    frames[0].save(out/"activity.gif", save_all=True, append_images=frames[1:],
                   loop=0, duration=[2000]+[100]*(len(frames)-2)+[1400], disposal=1)


def skyline(out):
    rng = Random(21)
    base = Image.new("RGB",(480,78))
    d = ImageDraw.Draw(base)
    for y in range(78):
        d.line((0,y,479,y),(18+y//4,26+y//2,44+y//2))
    d.ellipse((374,9,393,28),"#ffe8bd")
    d.ellipse((370,6,389,25),"#161f33")
    stars = [(rng.randrange(480),rng.randrange(35)) for _ in range(45)]
    lights = []
    for layer,color in enumerate(["#26394c","#192536","#101925"]):
        x = -2
        while x<480:
            w = rng.randrange(10,29)
            y = rng.randrange(24,54)+layer*9
            d.rectangle((x,y,x+w,78),color)
            if rng.random()<.35:
                d.rectangle((x+3,y-4,x+8,y),color)
                d.line((x+5,y-11,x+5,y),color)
            for a in range(x+3,min(x+w-2,479),5):
                for b in range(y+4,76,6):
                    if rng.random()<.25:
                        lights.append((a,b,layer,rng.choice(["#dca96b","#6c9aab","#7adab8"])))
            x+=w+1
    frames=[]
    for i in range(64):
        frame=base.copy()
        d=ImageDraw.Draw(frame)
        t=2*pi*i/64
        for j,(x,y) in enumerate(stars):
            if base.getpixel((x,y))[0]<31:
                v=int(140+45*cos(t+j))
                d.point((x,y),(v,v,v+25))
        for j,(x,y,layer,color) in enumerate(lights):
            if base.getpixel((x,y))[0]==[38,25,16][layer] and (j%13 or sin(t+j)>.1):
                d.rectangle((x,y,x+1,y+1),color)
        frames.append(frame.resize((960,156),Image.Resampling.NEAREST))
    frames[0].save(out/"skyline.gif",save_all=True,append_images=frames[1:],duration=140,loop=0)


def leetcode(out, username, panel, label, green, white, grey):
    """Keep the last successful snapshot if LeetCode is unreachable."""
    import json
    import re
    from urllib.request import Request, urlopen

    if not re.fullmatch(r"[A-Za-z0-9_-]+", username):
        raise ValueError("Invalid LeetCode username")
    query = """query profile($username: String!) {
      matchedUser(username: $username) {
        submitStatsGlobal { acSubmissionNum { difficulty count } }
      }
    }"""
    body = json.dumps({"query":query, "variables":{"username":username}}).encode()
    req = Request("https://leetcode.com/graphql/", data=body,
                  headers={"Content-Type":"application/json","Referer":f"https://leetcode.com/u/{username}/"})
    try:
        with urlopen(req, timeout=15) as response:
            user = json.load(response)["data"]["matchedUser"]
        solved = {row["difficulty"]:row["count"] for row in user["submitStatsGlobal"]["acSubmissionNum"]}
        im,d = panel(170)
        label(d,36,25,"> LEETCODE",21,green)
        for i,title in enumerate(["All","Easy","Medium","Hard"]):
            label(d,36+i*236,65,str(solved[title]),34,white,"Mono-Bold")
            label(d,36+i*236,115,"SOLVED" if i==0 else title.upper(),19,grey)
        im.save(out/"leetcode.png")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        if not (out/"leetcode.png").exists():
            raise
        print("LeetCode refresh skipped:",exc)
