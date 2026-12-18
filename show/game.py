"""The game itself: who typed what, who was right, and who's winning the month. Everything is kept in the show's own small database on this PC.
A viewer is known by their YouTube channel id, so changing a display name changes nothing. One answer each, the last one they sent in time."""
import calendar, hashlib, json, re, time, unicodedata
from . import viewers
SCHEMA = """
CREATE TABLE IF NOT EXISTS answers(night TEXT, q TEXT, who TEXT, letter TEXT, at REAL, ok INTEGER, pts INTEGER DEFAULT 0, season TEXT, PRIMARY KEY(night, q, who));
CREATE INDEX IF NOT EXISTS answers_season ON answers(season, who);
CREATE TABLE IF NOT EXISTS players(who TEXT PRIMARY KEY, name TEXT, at REAL, barred TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS nights(night TEXT PRIMARY KEY, season TEXT, body TEXT, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS asked(q TEXT PRIMARY KEY, at REAL, uses INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS winners(season TEXT PRIMARY KEY, who TEXT, name TEXT, pts INTEGER, at REAL, tied TEXT, told INTEGER DEFAULT 0);
"""
HOUSE = {"omar": ("Omar", .82), "hank": ("Hank Doubt", .55), "desire": ("Lady Desire", .60), "clyde": ("Reverend Clyde", .40)}        # name, how often they're right. They can't win
num = lambda s: int(hashlib.sha1(s.encode()).hexdigest()[:8], 16)


def letter(text, options=()):
    """A, B, C or D out of a chat message, or None. The letter on its own, with the odd bracket or mark round it, or the answer typed out in full."""
    t = unicodedata.normalize("NFKC", re.sub(r":[\w-]+:", " ", text or "")).strip()
    if re.fullmatch(r"[:;=xX]-?[D]+|D+-?[:;=]", t): return None            # a face, not an answer
    m = re.fullmatch(r"[\W_]*(?:answer\s*(?:is)?\s*)?([A-Da-d])[\W_]*", t) or re.fullmatch(r"([A-Da-d])\s*[).:,-]\s*\S.{0,40}", t)
    if m: return m[1].upper()
    m = re.fullmatch(r"([A-Da-d])\1{1,9}[\W_]*", t)
    if m: return m[1].upper()
    f = lambda x: re.sub(r"^(the|a|an) ", "", " ".join(viewers.plain(x.strip(" !?.,'\"")).split())) if not x.strip().isdigit() else x.strip(); k = [i for i, o in enumerate(options) if f(o) and f(o) == f(t)]
    return "ABCD"[k[0]] if len(k) == 1 else None


class Game:
    def __init__(s, mem, S):
        s.mem, s.S, s.now, s.heard = mem, S, None, 0.
        with mem.db: mem.db.executescript(SCHEMA)

    # ---- the calendar
    def clock(s): return time.time()
    def night(s, t=None): return time.strftime("%Y-%m-%d", time.localtime((t or s.clock()) - 4 * 3600))          # a game that runs past midnight is still tonight's
    def winner(s, season): r = s.mem.q("SELECT * FROM winners WHERE season=?", season); return dict(r[0]) if r else None
    def phase(s, t=None):
        """rehearsal, season, playoff or party, and the month it belongs to."""
        n = s.night(t); m = n[:7]
        if not s.counting(m): return "rehearsal", m
        if int(n[8:]) <= s.S["last_night"]: return "season", m
        w = s.winner(m); return ("playoff" if w and w["tied"] and not w["who"] else "party"), m
    def counting(s, m): return bool(s.S["contest"]) and m >= s.S["first_season"]
    def nights_left(s, t=None): n = s.night(t); return max(0, s.S["last_night"] - int(n[8:]) + 1)
    def window(s, t=None):
        h = time.strftime("%H:%M", time.localtime(t or s.clock())); return s.S["game_from"] <= h < s.S["game_until"]

    # ---- one question
    def begin(s, seg, season):
        q = seg["q"]; s.now = {"id": q["id"], "air": id(seg), "options": q["a"], "right": q["right"], "pts": q["pts"], "night": seg["night"], "season": season, "asked": None, "time": None, "shown": None}
    def moment(s, do):
        n = s.now
        if not n: return
        if do == "ask" and not n["asked"]: n["asked"] = s.clock()
        if do == "close" and not n["time"]: n["time"] = s.clock()
        if do == "reveal" and not n["shown"]: n["shown"] = s.clock(); s.house(n)
    def open(s): return bool(s.now and s.now["asked"] and (not s.now["shown"] or s.clock() - s.now["shown"] < 12))
    def house(s, n):
        for k, (name, skill) in HOUSE.items(): l = s.pick(k, n["id"], n["right"]); s.put(n, "house:" + k, name, l, n["shown"])
    def pick(s, k, q, right):
        """What a house player goes for. Always the same for the same question, so what she says matches the board."""
        r = num(k + q) / 0xffffffff; return right if r < HOUSE[k][1] else [x for x in "ABCD" if x != right][num(q + k) % 3]
    def hear(s, who, name, text, at):
        """A chat message. It counts if it was sent after the question went up and before the answer showed, however late it reached us."""
        n = s.now
        if not n or not n["asked"] or at < n["asked"] - 1 or (n["shown"] and at >= n["shown"]): return None
        l = letter(text, n["options"])
        if l: s.put(n, who, name, l, at)
        return l
    def put(s, n, who, name, l, at):
        ok = l == n["right"]
        s.mem.do("INSERT INTO answers(night, q, who, letter, at, ok, pts, season) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(night, q, who) DO UPDATE SET letter=excluded.letter, at=excluded.at, ok=excluded.ok, pts=excluded.pts WHERE excluded.at>=answers.at", n["night"], n["id"], who, l, at, int(ok), n["pts"] if ok else 0, n["season"])
        s.mem.do("INSERT INTO players(who, name, at) VALUES(?,?,?) ON CONFLICT(who) DO UPDATE SET name=excluded.name, at=excluded.at", who, name if who.startswith("house:") else viewers.speak_name(name) or f"Player {num(who) % 9000 + 1000}", at)

    # ---- the board
    def live(s):
        """What the screen needs while a question is up. The split isn't sent until the answer shows."""
        n = s.now
        if not n: return None
        R = s.mem.q("SELECT letter, COUNT(*) AS n FROM answers WHERE night=? AND q=? AND who NOT LIKE 'house:%' GROUP BY letter", n["night"], n["id"]); c = {r["letter"]: r["n"] for r in R}; out = {"id": n["id"], "in": sum(c.values())}
        if n["shown"]: out["split"] = [c.get(x, 0) for x in "ABCD"]; out["right"] = c.get(n["right"], 0); out["names"] = [r["name"] for r in s.mem.q("SELECT p.name FROM answers a JOIN players p ON p.who=a.who WHERE a.night=? AND a.q=? AND a.ok=1 AND a.who NOT LIKE 'house:%' ORDER BY RANDOM() LIMIT 6", n["night"], n["id"])]
        return out
    def table(s, season=None, night=None, house=True, most=10):
        w, a = ("a.night=?", night) if night else ("a.season=?", season)
        return [dict(r) for r in s.mem.q("SELECT a.who, p.name, p.barred, SUM(a.pts) AS pts, SUM(a.ok) AS ok, COUNT(*) AS n, MAX(a.at) AS last FROM answers a JOIN players p ON p.who=a.who WHERE " + w + ("" if house else " AND a.who NOT LIKE 'house:%'") + " GROUP BY a.who HAVING SUM(a.pts)>0 ORDER BY pts DESC, ok DESC, last ASC LIMIT ?", a, most)]
    def fit(s, season, n=200): return [r for r in s.table(season, house=False, most=n) if season not in (r["barred"] or "").split(",")]

    # ---- the end of the month
    def settle(s, t=None):
        """Once the last night is over, names the winner, or the people who tied. A tie is played off, never drawn. Returns the news, once."""
        n = s.night(t); done = s.winner(n[:7]); m = n[:7]
        if not s.counting(m) or int(n[8:]) < s.S["last_night"]: return None
        if int(n[8:]) == s.S["last_night"] and not s.mem.q("SELECT 1 FROM nights WHERE night=? AND done=1", n): return None
        if not done:
            top = s.fit(m)
            if not top: return None
            tied = [r for r in top if r["pts"] == top[0]["pts"]]
            return s.crown(m, top[0], t) if len(tied) == 1 else s.tie(m, tied, t)
        if done["who"]: return None
        ids = [x["who"] for x in json.loads(done["tied"])]; best = {}
        for r in s.mem.q("SELECT a.night, a.who, SUM(a.pts) AS pts FROM answers a JOIN nights d ON d.night=a.night AND d.done=1 WHERE a.season=? GROUP BY a.night, a.who", m + "-playoff"):
            if r["who"] in ids: best.setdefault(r["night"], {})[r["who"]] = r["pts"]
        for night in sorted(best):                                                       # the first playoff night somebody did better than the others
            b = best[night]; hi = max(b.values()); w = [k for k in b if b[k] == hi]
            if hi > 0 and len(w) == 1: return s.crown(m, next(x for x in json.loads(done["tied"]) if x["who"] == w[0]), t)
        return None
    def crown(s, m, r, t=None):
        y, k = map(int, m.split("-")); nxt = f"{y + k // 12}-{k % 12 + 1:02d}"                # the winner sits out the month their puppet joins
        s.mem.do("INSERT INTO winners(season, who, name, pts, at, tied) VALUES(?,?,?,?,?,'') ON CONFLICT(season) DO UPDATE SET who=excluded.who, name=excluded.name, pts=excluded.pts, at=excluded.at", m, r["who"], r["name"], r["pts"], t or s.clock())
        b = s.mem.q("SELECT barred FROM players WHERE who=?", r["who"])[0]["barred"]; s.mem.do("UPDATE players SET barred=? WHERE who=?", ",".join(x for x in {*filter(None, (b or "").split(",")), nxt}), r["who"]); return ("won", r)
    def pass_on(s, m):
        """The winner can't or won't accept. It goes to whoever came next that month, and the first one can play next month after all."""
        w = s.winner(m)
        if not w or not w["who"]: return None
        y, k = map(int, m.split("-")); nxt = f"{y + k // 12}-{k % 12 + 1:02d}"; b = s.mem.q("SELECT barred FROM players WHERE who=?", w["who"])[0]["barred"] or ""
        s.mem.do("UPDATE players SET barred=? WHERE who=?", ",".join(sorted({x for x in b.split(",") if x and x != nxt} | {m})), w["who"]); top = s.fit(m); return s.crown(m, top[0]) if top else None
    def tie(s, m, L, t=None): s.mem.do("INSERT INTO winners(season, who, name, pts, at, tied) VALUES(?,'','',?,?,?)", m, L[0]["pts"], t or s.clock(), json.dumps([{k: r[k] for k in ("who", "name", "pts")} for r in L])); return ("tied", L)
    def public(s):
        """What the website shows. Names and points, nothing that identifies anybody's account."""
        ph, m = s.phase(); f = lambda T: [{"name": r["name"], "pts": r["pts"], "right": r["ok"], **({"house": r["who"][6:]} if r["who"].startswith("house:") else {})} for r in T]
        return {"phase": ph, "season": m, "left": s.nights_left() if ph == "season" else 0, "month": f(s.table(m if ph != "rehearsal" else "rehearsal", most=25)), "winners": [{"season": r["season"], "name": r["name"], "pts": r["pts"]} for r in s.mem.q("SELECT * FROM winners WHERE who!='' ORDER BY season DESC LIMIT 12")], "at": int(s.clock())}
