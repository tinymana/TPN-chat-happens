"""Run with: npm test. Costs nothing and needs no connection."""
import collections, http.server, json, os, random, re, sys, tempfile, threading, time, unittest
os.environ.update(SHOW_SILENT="1", SHOW_HOME=tempfile.mkdtemp(), TPN_NO_SHARED_KEYS="1", TZ="America/Los_Angeles"); time.tzset(); os.environ.pop("SHOW_DEMO", None); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from show import engine as E, game as G, program as PR, script, viewers
at = lambda s: time.mktime(time.strptime(s, "%Y-%m-%d %H:%M"))


class Show(unittest.TestCase):
    @classmethod
    def setUpClass(c): E.setup(PR); c.P = E.P; c.g = c.P.game
    def setUp(s):
        for t in ("answers", "players", "nights", "asked", "winners"): s.P.mem.do("DELETE FROM " + t)
        s.T = [at("2027-01-05 19:00")]; s.g.clock = lambda: s.T[0]; s.g.now = None; E.QUEUE.clear(); E.DONE.clear(); E.NOW.update(air=None, seg=None); s.P.rehearse = False; E.S['contest'] = True; s.wait = s.P.board; s.P.board = lambda seg: s.wait(seg, 0)
    def tearDown(s): del s.P.board
    def play(s, answers=None, stop=None):
        """Plays one whole block the way the studio page does. answers(question) gives [(who, letter)]."""
        E.deal(); B = list(E.QUEUE); n = 0
        for it in B:
            seg = it["seg"]
            if it not in E.QUEUE: continue
            E.aired(it["air"])
            if seg["kind"] == "question":
                for do in ("ask", "close", "reveal"):
                    s.T[0] += 5; E.moment(it["air"], do)
                    if do == "ask":
                        for w, l in (answers or (lambda q: []))(seg["q"]): s.g.hear(w, w.title(), l, s.T[0] + 3)
                n += 1
                if n == stop: break
            s.T[0] += 20
        time.sleep(.15); E.QUEUE.clear(); return [x["seg"] for x in B]

    def test_letters(s):
        O = ["Four", "The Moon", "Denali", "8"]
        for t, w in {"a": "A", "B": "B", " c ": "C", "d!": "D", "(b)": "B", "A.": "A", "bbbb": "B", "answer is C": "C", "c) denali": "C", "the moon": "B", "Moon": "B", "denali!!": "C", "8": "D", "four": "A", "ｂ": "B", ":fire: A :fire:": "A"}.items(): s.assertEqual(G.letter(t, O), w, t)
        for t in ("a cat", "dad", "lol", "", "AB", "I think a", "E", ":D", "xD", "=D", "bad", "c u later", "hello", "a a a b"): s.assertIsNone(G.letter(t, O), t)
    def test_questions(s):
        Q = PR.box(); s.assertGreater(len(Q), 150); s.assertEqual(len({q["id"] for q in Q}), len(Q)); C = collections.Counter(q["right"] for q in Q); s.assertTrue(all(len(Q) * .14 < C[x] < len(Q) * .38 for x in "ABCD"), C)
        for q in Q:
            right = q["a"]["ABCD".index(q["right"])]; s.assertGreater(len(q["after"]), 12); s.assertNotIn(right.lower(), [x.lower() for x in q["a"] if x is not right]); s.assertNotRegex(q["after"], r"[—–]")
        s.assertGreaterEqual(min(collections.Counter(q["part"] for q in Q if q["practice"])[p] / PR.PLAN.count(p) for p in PR.PTS), 3)
    def test_no_answers_in_plain_sight(s):
        with open(PR.BOX + ".dat", "rb") as f: s.assertNotIn(b"Canberra", f.read())
        with open(os.path.join(E.ROOT, ".gitignore")) as f: s.assertIn("show/data/questions.txt", f.read())
    def test_shelf(s):
        d = os.path.join(E.ROOT, "episodes", "shelf"); L = [script.load(os.path.join(d, f)) for f in os.listdir(d)]; s.assertGreaterEqual(len(L), 12); s.assertEqual({x["kind"] for x in L}, set(PR.Program.FEATURES))
    def test_a_night(s):
        B = s.play(lambda q: [("ann", q["right"]), ("bob", "A"), ("cy", "nope")]); Q = [x for x in B if x["kind"] == "question"]; s.assertEqual(len(Q), 12); s.assertEqual([q["q"]["pts"] for q in Q], [100] * 5 + [150] * 2 + [200] * 4 + [300]); s.assertEqual({q["season"] for q in Q}, {"2027-01"}); s.assertFalse(any(s.P.box[q["q"]["id"]]["practice"] for q in Q))
        T = {r["who"]: r for r in s.g.table("2027-01")}; s.assertEqual(T["ann"]["pts"], 1900); s.assertEqual(T["ann"]["ok"], 12); s.assertNotIn("cy", T); s.assertLess(T.get("bob", {"pts": 0})["pts"], 1900); s.assertIn("house:omar", T)
        said = " ".join(l.get("text", "") for d in B if d["kind"] == "bye" for l in d["lines"]); s.assertTrue(said); s.assertTrue(s.P.mem.q("SELECT 1 FROM nights WHERE done=1"))
        again = s.play(); s.assertNotIn("2027-01", {x.get("season") for x in again}, "only one game a night counts")
        s.T[0] = at("2027-01-06 19:00"); C = s.play(); s.assertFalse({x["q"]["id"] for x in Q} & {x["q"]["id"] for x in C if x["kind"] == "question"}, "new questions the next night")
    def test_lines_never_repeat_in_a_game(s):
        for d in range(6, 12):
            s.T[0] = at(f"2027-01-{d:02d} 19:00"); n, ids = s.P.tonight(); w = [l["text"] for k, i in enumerate(ids) for l in s.P.question(s.P.box[i], k, n)["lines"] if l.get("text")]; R = {t: c for t, c in collections.Counter(w).items() if c > 1 and len(t) > 34}; s.assertFalse(R); s.P.mem.do("UPDATE nights SET done=1")
    def test_the_recordings_made_ahead_are_the_ones_used(s):
        want = {l["say"] for g in s.P.ahead() for l in g["lines"] if l.get("say")}; B = s.play(); s.assertTrue(all(l["say"] in want for g in B if g["kind"] == "question" for l in g["lines"] if l.get("say")))
    def test_timing(s):
        q = s.P.ahead()[0]; s.g.begin(q, "2027-01"); r = q["q"]["right"]; bad = next(x for x in "ABCD" if x != r); t = s.T[0]; s.assertIsNone(s.g.hear("x", "X", r, t), "before the question")
        s.g.moment("ask"); s.g.hear("x", "X", bad, t + 4); s.g.hear("x", "X", r, t + 9); s.T[0] = t + 30; s.g.moment("close"); s.g.hear("late", "Late", r, t + 33); s.T[0] = t + 45; s.g.moment("reveal"); s.assertIsNone(s.g.hear("cheat", "Cheat", r, t + 46), "after the answer")
        s.g.hear("x", "X", bad, t + 5); s.g.hear("slow", "Slow", r, t + 20)                                # two messages that reached us late
        T = {x["who"]: x["pts"] for x in s.g.table("2027-01", house=False)}; s.assertEqual(T, {"x": 100, "late": 100, "slow": 100})
        s.assertEqual(s.g.live()["right"], 3); s.assertEqual(sum(s.g.live()["split"]), 3)
    def test_the_split_is_secret_until_the_answer(s):
        q = s.P.ahead()[0]; s.g.begin(q, "2027-01"); s.g.moment("ask"); s.g.hear("x", "X", "A", s.T[0] + 1); s.assertEqual(s.g.live(), {"id": q["q"]["id"], "in": 1})
    def test_a_restart_in_the_middle(s):
        s.play(lambda q: [("ann", q["right"])], stop=5); s.P.game = G.Game(s.P.mem, E.S); s.P.game.clock = lambda: s.T[0]; s.g = s.P.game; type(s).g = s.g; B = s.play(lambda q: [("ann", q["right"])]); s.assertEqual(sum(x["kind"] == "question" for x in B), 7); s.assertEqual(s.g.table("2027-01", house=False)[0]["pts"], 1900)
    def month(s, who, m="2027-01", day=24):
        s.T[0] = at(f"{m}-{day} 19:00"); return s.play(who)
    def test_month_winner(s):
        s.T[0] = at("2027-01-10 19:00"); s.play(lambda q: [("ann", q["right"]), ("bob", q["right"])]); s.assertIsNone(s.g.winner("2027-01")); s.month(lambda q: [("ann", q["right"])]); w = s.g.winner("2027-01"); s.assertEqual((w["who"], w["pts"]), ("ann", 3800))
        s.T[0] = at("2027-01-25 19:00"); s.assertEqual(s.g.phase()[0], "party"); B = s.play(lambda q: [("bob", q["right"])]); s.assertIn("Ann", " ".join(l.get("text", "") for x in B if x["kind"] == "welcome" for l in x["lines"])); s.assertEqual(s.g.winner("2027-01")["who"], "ann"); s.assertEqual({x["season"] for x in B if x["kind"] == "question"}, {"2027-01-party"})
        s.month(lambda q: [("ann", q["right"]), ("bob", q["right"] if q["n"] < 5 else "A")], "2027-02"); s.assertEqual(s.g.winner("2027-02")["who"], "bob", "last month's winner sits this one out")
        s.month(lambda q: [("ann", q["right"])], "2027-03"); s.assertEqual(s.g.winner("2027-03")["who"], "ann", "and can come back the month after")
    def test_house_never_wins(s): s.month(None); s.assertIsNone(s.g.winner("2027-01")); s.assertTrue(s.g.table("2027-01"))
    def test_a_tie_is_played_off(s):
        both = lambda q: [("ann", q["right"]), ("bob", q["right"]), ("eve", q["right"] if q["n"] > 3 else "x")]; s.month(both); w = s.g.winner("2027-01"); s.assertEqual(w["who"], ""); s.assertEqual({x["who"] for x in json.loads(w["tied"])}, {"ann", "bob"})
        s.T[0] = at("2027-01-25 19:00"); s.assertEqual(s.g.phase()[0], "playoff"); B = s.play(both); s.assertEqual(s.g.winner("2027-01")["who"], "", "still level"); s.assertEqual({x["season"] for x in B if x["kind"] == "question"}, {"2027-01-playoff"})
        s.T[0] = at("2027-01-26 19:00"); s.play(lambda q: [("eve", q["right"]), ("bob", q["right"]), ("ann", "A")]); s.assertEqual(s.g.winner("2027-01")["who"], "bob", "only the tied players can win it"); s.assertEqual(s.g.phase()[0], "party")
    def test_the_winner_cant_accept(s):
        s.month(lambda q: [("ann", q["right"]), ("bob", q["right"] if q["n"] > 2 else "x")]); s.assertEqual(s.g.winner("2027-01")["who"], "ann"); s.assertEqual(s.P.do({"what": "next"}), ""); s.assertEqual(s.g.winner("2027-01")["who"], "bob"); B = {r["who"]: r["barred"] for r in s.P.mem.q("SELECT * FROM players")}; s.assertEqual(B["ann"], "2027-01"); s.assertEqual(B["bob"], "2027-02"); s.assertTrue(any("bob" in w.lower() for w in s.P.warn()))
    def test_december_rolls_over(s): s.month(lambda q: [("ann", q["right"])], "2027-12"); s.assertEqual(s.P.mem.q("SELECT barred FROM players WHERE who='ann'")[0]["barred"], "2028-01")
    def test_before_the_season_is_practice(s):
        s.T[0] = at("2026-12-20 19:00"); B = s.play(lambda q: [("ann", q["right"])]); Q = [x for x in B if x["kind"] == "question"]; s.assertEqual({x["season"] for x in Q}, {"rehearsal"}); s.assertTrue(all(s.P.box[x["q"]["id"]]["practice"] for x in Q)); s.assertEqual(s.g.table("2026-12"), []); s.T[0] = at("2026-12-24 19:00"); s.play(lambda q: [("ann", q["right"])]); s.assertIsNone(s.g.winner("2026-12"))
    def test_nothing_counts_until_the_rules_are_done(s): E.S["contest"] = False; s.month(lambda q: [("ann", q["right"])]); s.assertIsNone(s.g.winner("2027-01")); s.assertEqual(s.g.table("2027-01"), []); s.assertTrue(all(s.P.box[r["q"]]["practice"] for r in s.P.mem.q("SELECT q FROM asked")))
    def test_outside_the_window_is_practice(s): s.T[0] = at("2027-01-05 11:00"); B = s.play(lambda q: [("ann", q["right"])]); s.assertEqual({x["season"] for x in B if x["kind"] == "question"}, {"rehearsal"}); s.assertEqual(s.g.table("2027-01"), [])
    def test_rude_names_stay_off_the_board(s):
        q = s.P.ahead()[0]; s.g.begin(q, "2027-01"); s.g.moment("ask"); s.g.hear("u1", "xXfuckfaceXx", q["q"]["right"], s.T[0] + 1); n = s.g.table("2027-01", house=False)[0]["name"]; s.assertNotIn("fuck", n.lower()); s.assertTrue(n)
    def test_the_website_learns_nothing_private(s): s.play(lambda q: [("UCabcdefghijklmnop", q["right"])]); t = json.dumps(s.g.public()); s.assertNotIn("UCabc", t); s.assertIn("points" if 0 else "pts", t)
    def test_the_leaderboard_is_sent(s):
        got = []
        class H(http.server.BaseHTTPRequestHandler):
            def do_POST(h): got.append((h.headers["x-show-key"], json.loads(h.rfile.read(int(h.headers["content-length"]))))); h.send_response(200); h.send_header("content-length", "2"); h.end_headers(); h.wfile.write(b"{}")
            def log_message(*a): pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); was = E.S["board"], viewers.settings.keep
        try: viewers.settings.keep = lambda k, v: os.environ.__setitem__(k, v); E.S["board"] = f"http://127.0.0.1:{srv.server_port}/"; s.play(lambda q: [("ann", q["right"])]); viewers.publish(s.g, E.S); viewers.publish(s.g, E.S)
        finally: E.S["board"], viewers.settings.keep = was; srv.shutdown(); os.environ.pop("SHOW_WEB_KEY", None)
        s.assertEqual(len(got), 1, "only when it has changed"); s.assertRegex(got[0][0], r"^[\w-]{40,100}$"); s.assertEqual(next(r for r in got[0][1]["month"] if "house" not in r), {"name": "Ann", "pts": 1900, "right": 12})
    def test_the_page_gets_the_question(s):
        E.deal(); g = E.give(next(x for x in E.QUEUE if x["seg"]["kind"] == "question")); s.assertEqual(len(g["q"]["a"]), 4); s.assertEqual([l["do"] for l in g["lines"] if l["who"] == "do" and l["do"] in ("ask", "clock", "close", "reveal")], ["ask", "clock", "close", "reveal"])
    def test_length(s): E.deal(); n = sum(E.length(q["seg"]) for q in E.QUEUE) / 60; s.assertTrue(14 < n < 23, n)

    def test_youtube(s):
        """A stand-in for YouTube, with a clock that's nine seconds off from this PC's."""
        q = s.P.ahead()[0]; s.g.clock = time.time; s.g.begin(q, "2027-01"); s.g.moment("ask"); off = 9; iso = lambda t: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + ".5Z"; r = q["q"]["right"]; n = [0]; t0 = time.time()
        msg = lambda i, who, t, text: {"id": i, "snippet": {"type": "textMessageEvent", "publishedAt": iso(t + off), "displayMessage": text}, "authorDetails": {"channelId": who, "displayName": who.title()}}
        class H(http.server.BaseHTTPRequestHandler):
            def date_time_string(h, timestamp=None): return time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(time.time() + off))
            def do_GET(h):
                p = h.path.split("?")[0]; n[0] += 1
                d = {"/channels": {"items": [{"id": "UC", "contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]}, "/playlistItems": {"items": [{"contentDetails": {"videoId": "v1"}}]}, "/videos": {"items": [{"liveStreamingDetails": {"activeLiveChatId": "c1", "actualStartTime": "x"}}]},
                     "/liveChat/messages": {"nextPageToken": "n", "pollingIntervalMillis": 100, "items": [msg("1", "rosa", t0 + 1, r), msg("2", "early", t0 - 60, r), msg("1", "rosa", t0 + 1, r)]}}[p]
                b = json.dumps(d).encode(); h.send_response(200); h.send_header("content-length", str(len(b))); h.end_headers(); h.wfile.write(b)
            def log_message(*a): pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); was = viewers.YT; os.environ["YOUTUBE_KEY"] = "k" * 30; stop = threading.Event()
        try: viewers.YT = f"http://127.0.0.1:{srv.server_port}"; th = threading.Thread(target=viewers.listen, args=(s.g, E.S, lambda: True, stop), daemon=True); th.start(); time.sleep(1.2); stop.set(); th.join(3); st = viewers.CHAT["status"]
        finally: viewers.YT = was; os.environ.pop("YOUTUBE_KEY"); srv.shutdown()
        s.assertEqual(st, "listening"); s.assertEqual([x["who"] for x in s.g.table("2027-01", house=False)], ["rosa"])
if __name__ == "__main__": unittest.main()
