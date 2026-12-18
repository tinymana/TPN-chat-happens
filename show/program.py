"""Chat Happens! Twelve questions a night, played by whoever's in the chat. This file builds each night's game out of the question box and Valentina's lines."""
import calendar, hashlib, json, os, random, re, threading, time, zlib
from . import game as G, lines as B, script, viewers
H = "valentina"
script.KINDS.update(opening="Chat Happens!", welcome="Tonight", question="Question", board="The Board", news="The Winner", bye="Good Night", meet="Meet the House", story="Between You and Me", prize="The Prize", rules="How to Play"); script.WHO = (H, "do")
script.LOOKS = ("cam", "screen", "button", "left", "right", "up", "down", "away"); script.ACTS += ("buzz", "present", "kiss", "hair", "cheer", "fan"); script.SFX = ("correct", "buzzer", "tick", "drum", "cheer", "whoosh", "ding", "wah", "sparkle"); script.PROPS = ("none",); script.CAMS = ("main", "host", "close", "board", "wide", "button", "auto")
script.CUES.update(ask=.35, opt=0., clock=0., close=.5, house=0., reveal=.5); script.PANELS.update(q=lambda r: {"rows": r}, board=lambda r: {"rows": r})
script.SAY[:] = [(r"\bQ\b", "Q"), (r"\bK2\b", "K two"), (r"\b1,000 to 1,200\b", "one thousand to twelve hundred")]
SETTINGS = {"block_minutes": 25}; GAGS = {}; PLAN = ("easy",) * 5 + ("tpn",) * 2 + ("hard",) * 4 + ("last",); PTS = {"easy": 100, "tpn": 150, "hard": 200, "last": 300}; LABEL = {"easy": "Warm-Up", "tpn": "Do You Even Watch?", "hard": "It Gets Harder", "last": "Last Question"}
HERE = os.path.dirname(os.path.abspath(__file__)); MONTHS = "January February March April May June July August September October November December".split()
z = lambda t, m="warm", look="cam", act="": script.line(H, t, m, look, act); c = script.cue


BOX = os.path.join(HERE, "data", "questions"); PAD = hashlib.sha512(b"Roberto is the button").digest()
def pack(t): b = zlib.compress(t.encode(), 9); return bytes(x ^ PAD[i % 64] for i, x in enumerate(b))
def unpack(p):
    with open(p, "rb") as f: return zlib.decompress(bytes(x ^ PAD[i % 64] for i, x in enumerate(f.read()))).decode()
def box(text=None):
    """The question box: show/data/questions.dat (tools/box.py opens and closes it), and the producer's own .txt files in show/data/mine."""
    d = os.path.join(HERE, "data", "mine"); files = [("questions", text or unpack(BOX + ".dat"))]; out = []
    if not text and os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            if n.endswith(".txt"):
                with open(os.path.join(d, n), encoding="utf-8-sig") as f: files.append((n, f.read()))
    for p, t in files:
        part = None; practice = False
        if t:
            for no, l in enumerate(t.splitlines(), 1):
                l = l.strip(); at = f"{p}, line {no}"
                if not l or l[0] == "#": continue
                if l[0] == "[": part, _, x = l.strip("[]").partition(" "); practice = x == "practice"; continue
                r = [x.strip() for x in l.split("|")]
                if len(r) != 6 or part not in PTS or len({x.lower() for x in r[1:5]}) < 4 or not all(r) or len(r[0]) > 112 or any(len(x) > 26 for x in r[1:5]): raise script.Bad(f"{at}: a question needs six parts, four different answers of up to 26 letters, and a part of the show it belongs to")
                id = hashlib.sha1(r[0].lower().encode()).hexdigest()[:10]; k = list(range(4)); random.Random(id).shuffle(k)
                if all(re.fullmatch(r"[\d,.]+", x) for x in r[1:5]): k.sort(key=lambda i: float(r[1 + i].replace(",", "")))      # numbers go up in order
                out.append({"id": id, "part": part, "practice": practice, "text": r[0], "a": [r[1 + i] for i in k], "right": "ABCD"[k.index(0)], "after": r[5]})
    return out


def ord_(n): return script.ordinal(n)
def names(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]


class Program(__import__("show.engine", fromlist=["Plain"]).Plain):
    ID, NAME, HOST_NAME = "chat", "Chat Happens!", "Valentina"; LEAD = {"question": .35, "welcome": .6, "board": .5, "news": .8, "bye": .5}; WAIT = "Polishing the button"
    FEATURES = ("meet", "story", "prize", "rules"); WRITES = (); BUMP = B.BUMP; GAGS, SETTINGS = GAGS, SETTINGS; KEYS = [("YOUTUBE_KEY", "YouTube (reads the chat)")]
    CAMS = [("main", "The stage"), ("board", "The board"), ("host", "Valentina"), ("close", "Close"), ("button", "The button"), ("wide", "Wide")]
    THEME = ":root{--bg:#070b2e;--panel:#0e1550;--line:#2b3aa0;--ink:#fff8ea;--dim:#aebbf2;--hot:#e01e37;--gold:#ffc629;--head:Georgia,serif}"

    def start(s):
        s.game = G.Game(s.mem, s.S); s.box = {q["id"]: q for q in box()}; s.rehearse = False; s.told = None
        s.mem.do("DELETE FROM answers WHERE season='rehearsal' AND night<?", time.strftime("%Y-%m-%d", time.localtime(s.game.clock() - 3 * 86400)))
        s.E.job("The points", 30, s.keep_score, 5); s.E.job("The website", 60, lambda: viewers.publish(s.game, s.S), 20); s.E.job("The next game", 600, lambda: (s.tonight(), s.E.want()), 2)
    def say(s, bank, L, **k):
        x = s.mem.pick(bank, L, random.Random(), key=lambda v: v if isinstance(v, str) else v[0]); return x.format(**k) if isinstance(x, str) else [y.format(**k) for y in x]

    # ---- tonight's game
    def draw(s, old=False):
        """Twelve questions: ones never asked first, then whatever was asked longest ago. A rehearsal only ever uses the practice ones, so it gives nothing away."""
        last = {r["q"]: r["at"] for r in s.mem.q("SELECT q, at FROM asked")}; out = []
        for part in PLAN:
            L = [q for q in s.box.values() if q["part"] == part and q["practice"] == old and q["id"] not in out] or [q for q in s.box.values() if q["practice"] == old and q["id"] not in out]
            if old: random.shuffle(L)
            L.sort(key=lambda q: (last.get(q["id"], 0), 0 if old else G.num(q["id"] + "x"))); out.append(L[0]["id"])
        return out
    def tonight(s):
        """The game for the next night that counts, chosen ahead so its lines are recorded in time."""
        n = s.game.night(); r = s.mem.q("SELECT * FROM nights WHERE night=?", n)
        if r and r[0]["done"]: n = s.game.night(s.game.clock() + 86400); r = s.mem.q("SELECT * FROM nights WHERE night=?", n)
        ids = json.loads(r[0]["body"])["q"] if r else []
        if not r or any(i not in s.box or s.box[i]["practice"] == s.game.counting(n[:7]) for i in ids): ids = s.draw(old=not s.game.counting(n[:7])); s.mem.do("INSERT INTO nights(night, season, body) VALUES(?,?,?) ON CONFLICT(night) DO UPDATE SET body=excluded.body", n, n[:7], json.dumps({"q": ids}))
        return n, ids
    def ahead(s):
        if not hasattr(s, "game"): return []
        n, ids = s.tonight(); return [s.question(s.box[i], k, n) for k, i in enumerate(ids)]
    def counts(s):
        """Whether the game that's starting now is the one for points."""
        n = s.game.night(); return s.game.window() and not s.rehearse and not s.S["demo"] and not s.mem.q("SELECT 1 FROM nights WHERE night=? AND done=1", n)

    def question(s, q, k, night, fun=False):
        """One question, start to finish. Built the same way every time, so the recordings match."""
        R = random.Random(q["id"]); part = q["part"] if k < len(PLAN) - 1 or fun else "last"; pts = 0 if fun else PTS[PLAN[k]]; N = "Question " + script.spell(k + 1); a = q["a"]; seed = night if night[:2] == "20" else "try"
        def one(L, salt=""): p = list(range(len(L))); random.Random(seed + L[0] + salt).shuffle(p); return L[p[k % len(L)]]          # no line twice in one game
        intro = one(B.FUN) if fun else one(B.FIRST) if k == 0 else one(B.ROUND[PLAN[k]]).format(n=N, nl=N.lower()); first = [h for h in G.HOUSE]; R.shuffle(first)
        L = [z(intro, "warm", "cam", "gesture" if R.random() < .5 else ""), c("ask"), z(q["text"], "plain", "screen", "present")]
        for i, t in enumerate(a): L += [c("opt", i), {**z(f"{'ABCD'[i]}, {t}{'' if t[-1] in '.!?' else '.'}", "plain", "screen"), "say": script.say(f"{'ABCD'[i]}. {t}.")}]
        w = [one(B.WAIT)]; say = 2.0; each = len(w[0]) / 14.6; rest = max(2., s.S["guess_seconds"] - say - each - 1.4 - 8.6)
        L += [c("clock"), z(one(B.GO), "excited", "cam", "cheer"), c("beat", round(rest * .45, 1)), z(w[0], R.choice(("dry", "warm", "laugh")), "cam"), c("beat", round(rest * .55, 1)), z(one(B.TEN), "excited", "cam"), c("beat", 8.6)]
        L += [c("sfx", "buzzer"), c("close"), z(one(B.TIME), "excited", "button", "buzz"), z(one(B.HOLD), "warm", "cam")]
        for i, h in enumerate(first[:3]): L += [c("house", h), z(one(B.HOUSE[h]).format(l=s.game.pick(h, q["id"], q["right"])), ("dry", "warm", "laugh")[i], "cam" if i % 2 else "left")]
        L += [c("house", "all"), c("sfx", "drum"), z(one(B.DRUM) + "...", "whisper", "screen", "lean"), c("beat", 1.3), c("sfx", "correct"), c("reveal"), z(q["after"], "excited" if part == "last" else "warm", "cam", "cheer" if R.random() < .4 else "gesture"), c("beat", .9)]
        g = one(B.KNEW)
        if g: L.append(z(g, "dry", "cam"))
        g = {"kind": "question", "title": q["text"], "topic": "", "panels": {}, "lines": L, "sources": []}; g = script.finish(g, "question " + q["id"])
        g.update(id=f"q-{q['id']}-{k if not fun else 'fun'}", night=night, q={"id": q["id"], "n": k + 1, "of": len(PLAN), "pts": pts, "label": "Just for Fun" if fun else LABEL[PLAN[k]], "text": q["text"], "a": a, "right": q["right"], "fun": fun, "house": {h: s.game.pick(h, q["id"], q["right"]) for h in G.HOUSE}}); return g

    def part(s, kind, title, L, panels=None, **k):
        g = script.finish({"kind": kind, "title": title, "topic": "", "panels": panels or {}, "lines": L, "sources": []}, kind); g["id"] = kind + "-" + hashlib.sha1("".join(x.get("say", x.get("arg", "")) for x in g["lines"]).encode()).hexdigest()[:10]; g.update(k); return g
    def welcome(s, real):
        ph, m = s.game.phase(); n = s.game.nights_left(); last = ord_(s.S["last_night"]); w = s.game.winner(m)
        if not real or ph == "rehearsal": T = s.say("rehearsal", B.REHEARSAL)
        elif ph == "season": T = s.say("season", B.SEASON, last=last, left="Tonight's the last night" if n == 1 else f"There are {script.spell(n)} nights left")
        elif ph == "playoff": T = s.say("playoff", B.PLAYOFF, names=names([x["name"] for x in json.loads(w["tied"])]))
        else: T = s.say("party", B.PARTY, name=w["name"]) if w and w["who"] else s.say("rehearsal", B.REHEARSAL)
        return s.part("welcome", "Tonight", [z(t, ("warm", "excited", "warm")[i % 3], "cam", ("gesture", "", "kiss")[i % 3]) for i, t in enumerate(T)])
    def deal_names(s, season): return {"rehearsal": "rehearsal", "season": season, "playoff": season + "-playoff", "party": season + "-party"}
    def block(s, sh):
        E, g = s.E, s.game; real = s.counts(); s.rehearse = False; ph, m = g.phase(); n = g.night(); o = script.finish({"kind": "opening", "title": "Chat Happens!", "lines": [z(s.say("open", B.OPEN), "grand", "cam", "cheer")], "panels": {}}, "opening"); o["id"] = "opening-" + hashlib.sha1(o["lines"][0]["say"].encode()).hexdigest()[:8]
        if real: n, ids = s.tonight(); left = [k for k in range(len(ids)) if not s.mem.q("SELECT 1 FROM answers WHERE night=? AND q=?", n, ids[k])]; season = s.deal_names(m)[ph]
        elif g.window() and not s.S["demo"] and s.mem.q("SELECT 1 FROM nights WHERE night=? AND done=1", g.night()) and E.DONE and E.DONE[-1]["kind"] != "opening": return s.after_party(sh)
        else: ids = s.draw(old=True); left = list(range(len(ids))); season = "rehearsal"; n = "try-" + time.strftime("%Y%m%d%H%M%S", time.localtime(g.clock()))
        Q = {k: {**s.question(s.box[ids[k]], k, n), "season": season} for k in left}; mid = lambda *k: sh.take(*k, rested=False); out = [o, s.welcome(real)]; out += [mid("rules")] if len(left) == 12 else []
        for k in left:
            if k == 7: out.append(mid("prize"))
            out.append(Q[k])
            if k in (4, 10) and k != left[-1]: x = mid("meet", "story") if k == 4 else mid("story", "meet"); out += [{**x, "then": "board", "season": season, "night": n}] if x else []
        out += [{**(mid("story") or mid("meet")), "then": "final", "season": season, "night": n}] if left else []
        T = s.say("bye", B.BYE); out.append(s.part("bye", "Good night", [z(T[0], "warm", "cam", "gesture"), z(T[1], "warm", "cam", "kiss")], over=n if real else "")); return out
    def after_party(s, sh):
        """The real game's over for tonight. Until the next show starts she talks, and asks a few for fun."""
        ids = s.draw(old=True)[:3]; out = []
        for i in ids: x = sh.any(); out += [x] if x else []; out.append({**s.question(s.box[i], PLAN.index(s.box[i]["part"]), "fun-" + time.strftime("%Y%m%d", time.localtime(s.game.clock())), fun=True), "season": "fun"})
        return out

    # ---- as it happens
    def honest(s, seg): return None if seg.get("over") and s.mem.q("SELECT 1 FROM nights WHERE night=? AND done=1", seg["over"]) else seg
    def aired(s, seg):
        if seg["kind"] == "question":
            s.game.begin(seg, seg.get("season", "rehearsal"))
            if re.fullmatch(r"\d{4}-\d\d-\d\d", seg["night"]): s.mem.do("INSERT INTO asked(q, at, uses) VALUES(?,?,1) ON CONFLICT(q) DO UPDATE SET at=excluded.at, uses=uses+1", seg["q"]["id"], s.game.clock())
        elif seg.get("then"): threading.Thread(target=s.board, args=(seg,), daemon=True).start()
        if seg.get("over"): s.mem.do("UPDATE nights SET done=1 WHERE night=?", seg["over"]); s.keep_score()
    def moment(s, seg, do):
        if seg["kind"] == "question": s.game.moment(do)
    def board(s, seg, wait=12):
        """The standings, read out with the names that are on them. Waits for the last letters to land, then goes in next."""
        time.sleep(wait if not s.E.SILENT else 0); g, season = s.game, seg["season"]; final = seg["then"] == "final"; month = season != "rehearsal" and not season.endswith("party"); people = g.table(season, house=False, most=5) if month else g.table(night=seg["night"], house=False, most=5); every = g.table(season, most=8) if month else g.table(night=seg["night"], most=8)
        rows = [{"name": r["name"], "pts": r["pts"], **({"house": r["who"][6:]} if r["who"].startswith("house:") else {})} for r in every]; P = {"b": {"type": "board", "title": "Tonight" if not month else "Playoff" if "playoff" in season else MONTHS[int(season[5:7]) - 1], "rows": rows}}; L = [z(s.say("board", B.BOARD), "excited", "screen", "present"), c("show", "b"), c("beat", .5)]
        if not people: L = [z(x, ("excited", "laugh", "warm")[i], "screen" if i == 0 else "cam", "present" if i == 0 else "") for i, x in enumerate(s.say("nobody", B.NOBODY))]; L.insert(1, c("show", "b"))
        else:
            a = people[0]; f = lambda r: f"{r['pts']:,}"; L += [c("sfx", "sparkle"), z(s.say("lead1", B.LEAD1, a=a["name"], p=f(a)), "excited", "screen", "cheer")]
            if len(people) > 1: L.append(z(s.say("lead2", B.LEAD2, a=a["name"], b=people[1]["name"], p=f(people[1])), "warm", "screen"))
            if len(people) > 2: L.append(z(s.say("lead3", B.LEAD3, c=people[2]["name"]), "warm", "cam"))
            h = next((r for r in every if r["who"].startswith("house:")), None); t = g.table(night=seg["night"], house=False, most=1)
            if final and month and t: L.append(z(s.say("tonight", B.TONIGHT, a=t[0]["name"], p=f(t[0])), "warm", "cam", "gesture"))
            elif h: L.append(z(s.say("houseup", B.HOUSEUP, p=f(h), h=h["name"]), "dry", "cam"))
        L.append(c("beat", .8)); s.E.insert(s.part("board", "The board", L, P))
    def keep_score(s):
        """Names the winner when the month's last game is over, and has Valentina announce it."""
        r = s.game.settle()
        if r:
            what, x = r; s.mem.say(f"The month is won by {x['name']} with {x['pts']:,} points." if what == "won" else "The month ended in a tie. It's played off tomorrow night."); s.news(what, x)
    def news(s, what, x):
        if what == "won": T = s.say("won", B.WON, name=x["name"], p=f"{x['pts']:,}"); L = [z(T[0], "warm", "button"), z(T[1], "whisper", "cam", "lean"), c("sfx", "drum"), c("beat", 1.8), c("sfx", "cheer"), z(T[2], "grand", "cam", "cheer"), c("beat", .6), z(T[3], "excited", "cam", "cheer"), z(T[4], "tender", "cam", "kiss")]
        else: T = s.say("tied", B.TIED, names=names([r["name"] for r in x])); L = [z(T[0], "warm"), c("beat", .9), z(T[1], "disbelief", "cam", "gesture"), z(T[2], "stern", "cam", "point")]
        s.E.insert(s.part("news", "The winner" if what == "won" else "It's a tie", L, confetti=what == "won"))

    # ---- the page and the dashboard
    def ticker(s): g = s.game; return {"credit": "", "game": g.live(), "chat": viewers.CHAT["status"] == "listening"}
    def warn(s):
        out = []; n = s.game.night(); left = [q for q in s.box if not s.box[q]["practice"] and not s.mem.q("SELECT 1 FROM asked WHERE q=?", q)]
        if len(left) < 36: out.append(f"{len(left)} questions haven't been asked yet. Ask Claude for more before they start repeating.")
        if viewers.CHAT["status"] != "listening" and s.E.on_air(): out.append("The chat isn't being read: " + viewers.CHAT["status"] + ". Nobody can score until it is.")
        for r in s.mem.q("SELECT * FROM winners WHERE who!='' AND told=0"): out.append(f"{r['name']} won {MONTHS[int(r['season'][5:7]) - 1]}. Get in touch with them from youtube.com/channel/{r['who']}, then press \"I've told the winner\". If they say no, or the rules don't let them win, press \"They can't accept\" and it goes to whoever came next.")
        return out
    def boxes(s):
        g = s.game; ph, m = g.phase(); lab = {"rehearsal": "Practice until the rules are finished" if not s.S["contest"] else f"Practice until {MONTHS[int(s.S['first_season'][5:]) - 1]}", "season": f"{MONTHS[int(m[5:]) - 1]}, {g.nights_left()} nights left", "playoff": "Playoff", "party": "Just for fun until the 1st"}[ph]; T = g.table(m if ph != "rehearsal" else "rehearsal", most=15); w = s.mem.q("SELECT * FROM winners WHERE who!='' AND told=0")
        return [{"title": f"Standings. {lab}", "rows": [[str(i + 1), r["name"] + (" (house)" if r["who"].startswith("house:") else ""), f"{r['pts']:,}", f"{r['ok']} right"] for i, r in enumerate(T)] or [["No points yet"]], "buttons": [["Run a rehearsal now", "rehearse"]] + ([["I've told the winner", "told"], ["They can't accept", "next"]] if w else [])}]
    def do(s, d):
        if d.get("what") == "rehearse": s.rehearse = True; s.E.rebuild(); s.E.command("break"); return ""
        if d.get("what") == "told": s.mem.do("UPDATE winners SET told=1 WHERE who!=''"); return ""
        if d.get("what") == "next":
            w = s.mem.q("SELECT season FROM winners WHERE who!='' AND told=0 ORDER BY season DESC LIMIT 1")
            if not w: return "There's no winner waiting."
            r = s.game.pass_on(w[0]["season"])
            if not r: return "Nobody else scored that month."
            s.mem.say(f"It goes to {r[1]['name']}, who came next."); s.news(*r); return ""
        return None
