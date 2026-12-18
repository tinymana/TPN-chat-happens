"""The question box. The repo is public, so the questions go out scrambled and nobody can read ahead or search them while they play.
   python tools/box.py open      makes show/data/questions.txt, which git ignores. Edit that
   python tools/box.py close     checks every question and packs it into show/data/questions.dat, which is what the show reads"""
import collections, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, ROOT); os.environ.setdefault("SHOW_SILENT", "1")
from show import program as P
TXT, DAT = P.BOX + ".txt", P.BOX + ".dat"
if sys.argv[1:] == ["open"]:
    with open(TXT, "w", encoding="utf-8", newline="\n") as f: f.write(P.unpack(DAT))
    print("Edit", os.path.relpath(TXT, ROOT))
elif sys.argv[1:] == ["close"]:
    with open(TXT, encoding="utf-8") as f: t = f.read()
    q = P.box(t); same = [k for k, n in collections.Counter(x["text"].lower() for x in q).items() if n > 1]
    if same: sys.exit("Asked twice: " + same[0])
    with open(DAT, "wb") as f: f.write(P.pack(t))
    print(len(q), "questions.", dict(collections.Counter((x["part"] + (" practice" if x["practice"] else "")) for x in q)))
else: print(__doc__)
