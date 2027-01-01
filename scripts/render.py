"""Original pixel workspace. No paid services, browser scripts or personal access token."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from urllib.request import Request, urlopen
from urllib.parse import quote, urlencode
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import argparse, json, os, random, re

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "profile.json").read_text())
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
FONT = ImageFont.load_default(size=10)
SMALL = ImageFont.load_default(size=9)
TITLE = ImageFont.load_default(size=22)
MEDIUM = ImageFont.load_default(size=14)
ACC = CFG["accent"]
USER = CFG["username"]
NOW = datetime.now(ZoneInfo(CFG["timezone"]))
LANG_COLORS = {"Python":"#e5b84b","JavaScript":"#f4d35e","TypeScript":"#5b9dd9","C++":"#dc779b","Java":"#d89163","C":"#8ca3ca","HTML":"#e68b68","CSS":"#a696df","Shell":"#7cbe88","Jupyter Notebook":"#e99b61"}
def fetch(url, github=False):
    headers = {"User-Agent":"pixel-workspace-profile"}
    if github:
        headers.update({"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
        if os.getenv("GITHUB_TOKEN"): headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url,headers=headers),timeout=15) as r:
        return json.load(r)

def clean(s):
    return re.sub(r'[^\x20-\x7e]', ' ', str(s)).strip()

def data(offline):
    current = {"temperature_2m":None,"weather_code":None,"is_day":6<=NOW.hour<18}
    lines = ["$ ls ~/projects", "digivault-BFB", "Engram", "HELP_me_BUNK", "Wethrfork", "PRECURSA", "KAVACH", "$ activity sync pending"]
    skills = CFG["skills"]
    stats = (25, 8, None, None) if offline else None
    if not offline:
        try:
            params = urlencode({"latitude":CFG["latitude"],"longitude":CFG["longitude"],"current":"temperature_2m,weather_code,is_day","timezone":CFG["timezone"]})
            current.update(fetch("https://api.open-meteo.com/v1/forecast?"+params)["current"])
        except Exception as e:
            print("Weather unavailable:", e)
        try:
            base = "https://api.github.com/users/"+quote(USER,safe="")
            profile = fetch(base,True)
            repos = []
            for page in range(1,11):
                result = fetch(base+"/repos?type=owner&per_page=100&page="+str(page),True)
                repos.extend(result)
                if len(result)<100: break
            own = [r for r in repos if not r.get("fork")]
            counts = {}
            for repo in own:
                lang = repo.get("language")
                if lang: counts[lang] = counts.get(lang,0)+1
            skills = sorted(counts,key=lambda k:(-counts[k],k)) or skills
            stats = (profile["public_repos"],profile["followers"],sum(r.get("stargazers_count",0) for r in own),len(counts))
        except Exception as e:
            print("Profile/repositories unavailable:",e)
        try:
            events = fetch(base+"/events/public?per_page=100",True)
            recent = []
            seen = set()
            ignore = {x.lower() for x in CFG.get("ignore_activity_repos",[])}
            for event in events:
                repo = event["repo"]["name"]
                if repo.split("/")[-1].lower() in ignore: continue
                p = event.get("payload",{})
                short = repo.split("/")[-1]
                typ = event.get("type")
                if typ=="PushEvent":
                    sha = p.get("head","")
                    if not sha: continue
                    if (repo,sha) in seen: continue
                    seen.add((repo,sha))
                    try:
                        commit = fetch("https://api.github.com/repos/"+quote(repo,safe="/")+"/commits/"+quote(sha,safe=""),True)
                        msg = clean(commit["commit"]["message"].splitlines()[0])
                    except Exception:
                        msg = "pushed "+sha[:7]
                    recent.append(short+": "+msg)
                elif typ=="PullRequestEvent":
                    recent.append(short+": "+clean(p.get("action","updated"))+" PR #"+str(p.get("number","")))
                elif typ=="CreateEvent":
                    recent.append(short+": created "+clean(p.get("ref_type","ref")))
                if len(recent)>=8: break
            lines = ["$ public activity --latest"]+recent if recent else ["$ public activity --latest", "> no recent public events", "> new activity appears here"]
        except Exception as e:
            lines=["$ public activity --latest", "> GitHub sync unavailable", "> will retry on next refresh"]
            print("Activity unavailable:",e)
    return current,lines,skills,stats

def fit(d,t,maxw,font=FONT):
    t=clean(t)
    if d.textlength(t,font=font)<=maxw: return t
    while t and d.textlength(t+"...",font=font)>maxw: t=t[:-1]
    return t+"..."

def conditions(weather,month):
    day=bool(weather["is_day"])
    code=weather["weather_code"]
    snow=(not day and month in CFG["winter_months"]) or code in (71,73,75,77,85,86)
    return day,snow

def room(frame,weather,lines,skills):
    from PIL import ImageFilter,ImageChops
    import math
    W,H=480,246
    im=Image.new("RGB",(W,H),"#1e2130")
    d=ImageDraw.Draw(im)
    def r(x,y,w,h,c):
        d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def glow(x,y,a,b,c,power):
        mask=Image.new("L",(W,H))
        mask.paste(Image.radial_gradient("L").point(lambda v:int(power*(1-v/255)**2)).resize((2*a,2*b)),(x-a,y-b))
        im.paste(c,(0,0,W,H),mask)
    def label(x,y,t,c,font=SMALL):d.text((x,y),t,font=font,fill=c)
    t=frame*math.tau/48
    rng=random.Random(8)
    for x in range(0,W,36):
        r(x,0,36,196,rng.choice(["#202332","#1f2231","#212433"]))
        r(x,0,1,196,"#1c202e")
    glow(246,105,204,170,"#3c4354",102)
    glow(75,74,150,142,"#435489",96)
    glow(414,58,75,75,"#50483f",56)
    # Window recess and reflected moonlight
    r(15,23,123,100,"#181c29");r(17,25,119,94,"#101520")
    day,snow=conditions(weather,NOW.month)
    if day:
        glow(75,68,365,290,"#a8c4de",104)
        glow(117,179,200,99,"#d6c7a6",50)
    code=weather.get("weather_code")
    sky=Image.new("RGB",(109,85));sd=ImageDraw.Draw(sky)
    for y in range(85):
        k=y/85
        sd.line((0,y,109,y),fill=(int(57+66*k),int(97+56*k),int(145+36*k)) if day else (int(10+15*k),int(17+21*k),int(42+29*k)))
    for j in range(21):
        x,y=rng.randrange(109),rng.randrange(66)
        v=int(145+65*math.sin(t+j))
        if not day:sd.point((x,y),fill=(v,v,min(v+25,255)))
    if day and code in (0,1,2,None):sd.ellipse((76,9,89,22),fill="#ffdda1")
    elif not day:
        sd.ellipse((74,8,88,22),fill="#f9eed2");sd.ellipse((78,5,91,18),fill="#0e1631")
    if code in (3,45,48) or (code is not None and code>=51):
        sky=Image.blend(sky,Image.new("RGB",sky.size,"#93a6b4" if day else "#263047"),.62)
        sd=ImageDraw.Draw(sky)
    if code not in (None,0):
        for x,y in [(12,27),(63,36)]:
            x+=round(4*math.sin(t))
            sd.polygon([(x,y),(x+6,y),(x+6,y-4),(x+19,y-4),(x+19,y),(x+28,y),(x+28,y+4),(x,y+4)],fill="#acbdcc" if day else "#263454")
    for x in range(0,109,7):
        h=rng.randrange(4,16)
        sd.rectangle((x,85-h,x+6,85),fill="#121b30" if not day else "#364b64")
        for j in range(2):
            if rng.random()<.4:sd.point((x+2+j*3,87-h),fill="#b48d63")
    if snow:
        for i in range(47):
            x=(i*37+round(3*math.sin(t+i)))%109
            y=(i*23+frame*85*(1+i%2)//48)%85
            size=1 if i%4==0 else 0
            sd.rectangle((x,y,x+size,y+size),fill="#f1f6ff" if size else "#abbfdb")
        sd.line((0,84,108,84),fill="#c6d9ed")
    elif code and code>=51:
        for i in range(31):
            x=(i*37-frame*109//48)%109;y=(i*17+frame*85//12)%85
            sd.line((x,y,x-1,y+3),fill="#8fa4be")
    im.paste(sky,(22,29))
    glow(103,44,29,28,"#c0cbff",36)
    r(74,27,5,91,"#101624");r(19,69,115,5,"#101624")
    r(14,119,123,6,"#121724");r(12,116,125,6,"#64493e");r(12,116,125,1,"#9b7963")
    r(17,122,114,2,"#382d2f")
    # Cream pixel lettering
    glyphs={'H':[17,17,17,31,17,17,17],'A':[14,17,17,31,17,17,17],'R':[30,17,17,30,20,18,17],'D':[30,17,17,17,17,17,30],'I':[31,4,4,4,4,4,31],'K':[17,18,20,24,20,18,17],'S':[15,16,16,14,1,1,30],'N':[17,25,25,21,19,19,17],'G':[15,16,16,23,17,17,14]}
    name=CFG["name"].upper()[:14]
    width=len(name)*12+10
    x=236-width//2
    glow(236,36,125,56,"#e9b879",41)
    r(x-3,21,width+6,30,"#171924");r(x,23,width,24,"#ad8860");r(x,23,width,22,"#f0dfb9");r(x+1,23,width-2,1,"#fff2d3")
    for i,ch in enumerate(name):
        if ch in glyphs:
            for j,row in enumerate(glyphs[ch]):
                for k in range(5):
                    if row&(16>>k):r(x+6+i*12+k*2,27+j*2,2,2,"#392d2a")
        elif ch!=' ':label(x+6+i*12,25,ch,"#392d2a",MEDIUM)
    # Floorboards with shadows
    r(0,190,W,56,"#332623");r(0,190,W,4,"#563c32")
    for y in [196,205,217,232]:
        r(0,y,W,1,"#241d20");r(0,y+1,W,1,"#47312a")
        for x in range(rng.randrange(110),W,113):r(x,y+1,1,8,"#271e1e")
    for i in range(145):r(rng.randrange(W),rng.randrange(195,245),rng.randrange(3,26),1,rng.choice(["#3d2b26","#2e2221"]))
    glow(168,195,161,61,"#b66428",61)
    for x,y,a in [(244,196,122),(92,197,34),(399,197,44)]:glow(x,y,a,12,"#080d17",231)
    # Clock and paired shelves
    d.ellipse((398,20,433,55),fill="#121621");d.ellipse((400,21,430,51),fill="#a48d74");d.ellipse((401,22,429,50),fill="#eedfbe")
    for i in range(12):
        a=i*math.pi/6;r(415+round(12*math.sin(a)),36-round(12*math.cos(a)),1,1,"#817467")
    for a,l in [((NOW.hour+NOW.minute/60)*math.pi/6,8),(NOW.minute*math.pi/30,11)]:
        d.line((415,36,415+round(math.sin(a)*l),36-round(math.cos(a)*l)),fill="#312925",width=1)
    r(414,35,3,3,"#49352b")
    for y in (97,136):
        r(370,y+3,91,7,"#181b27");r(368,y,94,6,"#654634");r(368,y,94,1,"#936d50");r(372,y+5,85,2,"#3e2e2c")
    for i,lang in enumerate(skills[:10]):
        x=371+sum([15,11,9,8,6,10,8,8,7,7][:i]);w=[14,10,8,7,5,9,7,7,6,6][i];h=[23,19,25,21,27,20,22,19,20,21][i]
        col=LANG_COLORS.get(lang,"#7789a8")
        r(x,97-h,w,h,col);r(x,97-h,1,h,"#edd7b0");r(x,100-h,w,2,"#463c3b");r(x,93,w,1,"#675349")
    # Plant and fired clay pot
    r(89,139,4,36,"#36724d")
    for x,y,w in [(73,148,18),(92,142,16),(76,161,16),(93,156,13)]:
        r(x,y,w,5,"#418455");r(x+1,y-1,w-3,2,"#69a469")
    r(77,173,27,22,"#945338");r(79,176,20,18,"#b16a47");r(75,171,31,5,"#c17d52");r(76,176,29,2,"#794331")
    # Lamp cone with feathered edges
    mask=Image.new("L",(W,H));md=ImageDraw.Draw(mask)
    md.polygon([(151,81),(173,81),(202,145),(128,145)],fill=43)
    im.paste("#ffd898",(0,0,W,H),mask.filter(ImageFilter.GaussianBlur(3)))
    glow(160,86,86,97,"#ffb149",92)
    glow(163,142,88,38,"#ffad53",94)
    r(159,81,4,61,"#493e38");r(159,82,1,58,"#a58254");r(149,139,25,3,"#715744")
    r(147,71,29,11,"#d19b50");r(147,72,28,8,"#f9c269");r(149,80,25,2,"#fff2b8")
    # Monitor
    glow(242,102,118,87,"#438e90",68)
    r(177,58,135,82,"#101621");r(178,58,132,79,"#3a4350");r(179,58,130,1,"#748087")
    r(182,62,124,70,"#111d25");r(238,136,10,6,"#40454a");r(226,140,35,2,"#5d5a52")
    scr=Image.new("RGB",(122,68),"#111f27");sd=ImageDraw.Draw(scr)
    cmd=os.getenv("ROOM_GIT_COMMAND","")
    valid=bool(re.fullmatch("[a-z][a-z-]{0,17}",cmd))
    sd.text((3,1),"$ git "+cmd if valid else "$ git",font=FONT,fill="#fff1c8")
    sd.line((2,15,119,15),fill="#385359")
    log=Image.new("RGB",(122,51),"#111f27")
    sd=ImageDraw.Draw(log)
    stream=[line for line in lines if not line.startswith("$")]+["  > public activity"]
    shift=frame*len(stream)*11//48
    for i in range(8):
        line=stream[(shift//11+i)%len(stream)]
        sd.text((2,i*11-shift%11),fit(sd,line,118,SMALL),font=SMALL,fill="#c3d2d5" if line.startswith("$") else ACC)
    scr.paste(log,(0,17))
    im.paste(scr,(183,63));r(300,134,3,1,ACC)
    # Solid walnut desk, mug and steam
    for x in (151,329):
        r(x,151,8,41,"#49332c");r(x,151,2,40,"#75513c");r(x,152,8,5,"#302528")
    r(141,142,205,12,"#5b3b2e");r(141,142,205,6,"#89583d");r(141,142,205,1,"#d09360")
    glow(170,143,30,7,"#ffbb66",127);glow(243,141,57,10,"#72bcab",54)
    r(300,126,14,16,"#c8bca6");r(301,126,9,15,"#e4dcca");r(313,129,5,7,"#d2c5af");r(314,131,2,3,"#252c38");r(301,126,12,2,"#755041")
    for i in range(2):
        u=(frame*2+i*24)%48
        r(305+round(2*math.sin(t*2+i)),122-u//4,1,3,"#697179" if u<28 else "#444e5a")
    # Chair silhouette
    r(252,134,28,31,"#1b222e");r(255,135,22,27,"#2d3643");r(255,135,22,1,"#485361")
    r(232,160,46,6,"#303946");r(232,160,32,1,"#49515b");r(249,166,6,25,"#252934");r(237,189,31,3,"#212630")
    if CFG.get("pet",True):
        dy=round((1+math.sin(t*2))*.6)
        r(381,184+dy,36,11-dy,"#c58454");r(384,182+dy,30,9,"#e4a667");r(384,191,31,4,"#f3c386")
        r(407,177,13,14,"#e4a461");r(407,174,4,5,"#e4a461");r(417,174,4,6,"#e4a461")
        r(410,183,3,1,"#71442f");r(417,183,2,1,"#71442f");r(411,187,8,3,"#f4c589")
        r(367,189,16,4,"#bd7951");r(364,188+round(math.sin(t)),5,4,"#e3a363")
        for i in range(2):
            u=(frame+24*i)%48
            if u<39:label(425+u//8,169-u//2,"z" if u<20 else "Z","#9294a4" if u<26 else "#61657a")
    temp=weather.get("temperature_2m")
    if temp is not None:
        label(18,126,CFG["city"]+"  "+str(round(temp))+" C","#c2cdd9")
    return im

def stats_card(stats,offline):
    im=Image.new("RGB",(520,76),"#202638");d=ImageDraw.Draw(im)
    values=stats or (None,None,None,None)
    labels=["PUBLIC REPOS","FOLLOWERS","OWN REPO STARS","PRIMARY LANGS"]
    for i,(label,value) in enumerate(zip(labels,values)):
        x=6+i*129;d.rounded_rectangle((x,5,x+121,69),radius=3,fill="#141e2c",outline="#344459")
        d.rectangle((x+8,13,x+11,16),fill=ACC)
        d.text((x+16,10),label,font=SMALL,fill="#a8baca")
        d.text((x+10,26),"--" if value is None else f"{value:,}",font=TITLE,fill="#e8e4d5")
        d.text((x+10,54),"pending sync" if value is None else ("profile snapshot" if offline else "public GitHub"),font=SMALL,fill="#879dae")
    im.resize((1040,152),Image.Resampling.NEAREST).save(OUT/"stats.png")

def main():
    p=argparse.ArgumentParser();p.add_argument("--offline",action="store_true");p.add_argument("--preview-only",action="store_true");args=p.parse_args()
    weather,lines,skills,stats=data(args.offline)
    frames=[room(i,weather,lines,skills).resize((960,492),Image.Resampling.NEAREST) for i in range(48)]
    frames[0].save(OUT/"workspace-preview.png")
    if stats or not (OUT/"stats.png").exists(): stats_card(stats,args.offline)
    if not args.preview_only:
        palette=frames[0].quantize(colors=256);frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
        frames[0].save(OUT/"workspace.gif",save_all=True,append_images=frames[1:],duration=140,loop=0,optimize=False,disposal=1)
    print("Rendered",len(frames),"frames; public stats:",stats)
if __name__=="__main__": main()
