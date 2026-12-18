# Chat Happens! with Valentina Vega

The trivia game the chat plays, on [The Puppet Network](https://www.thepuppet.network). Twelve questions a night. You type A, B, C or D in the YouTube chat. Whoever has the most points at the end of the month gets their own puppet on the network.

## Put it on the streaming PC

The TPN Control Center installs it by itself when the network's schedule says it's ready. To do it by hand, in PowerShell:

    irm https://raw.githubusercontent.com/tinymana/TPN-chat-happens/main/install.ps1 | iex

It shares the voices Your Weather Live already installed, and the YouTube key Omar already has.

| What | Address |
|---|---|
| Dashboard, with the standings and the practice button | http://127.0.0.1:8017/ |
| OBS browser source, 1920 x 1080, with "Control audio via OBS" on | http://127.0.0.1:8017/studio/?obs |

## How the game works

- One counted game a night, started between 6:50 and 11:00 PM on this PC's clock. Any other time it plays practice questions, and she says so.
- 5 questions at 100 points, 2 about the network's own shows at 150, 4 at 200, and the last one at 300. That's 1,900 a night.
- Each account gets one answer per question. The last letter sent before the answer shows is the one that counts, by YouTube's clock. The stream runs behind for viewers, so letters sent during "time's up" still land.
- The month closes after the game on the 24th. A tie is played off the next night, never drawn. The winner sits out the following month.
- Omar, Hank Doubt, Lady Desire and Reverend Clyde play along. They can't win.
- If a winner can't accept, "They can't accept" on the dashboard passes it to the next player.
- **Nothing counts until `contest` is on**, and that waits for the official rules in `rules.html`.

It costs nothing to run. Every question and line is written ahead, and reading the chat fits in YouTube's free allowance.

## Add questions

The repo is public, so the questions are packed where nobody can search them during a game.

    python tools/box.py open       # makes show/data/questions.txt
    python tools/box.py close      # checks them and packs them

You can also drop a `.txt` in `show/data/mine/` on the PC. A counted month uses about 290 questions: 120 easy, 48 about the network, 96 hard and 24 last ones. The dashboard warns when fewer than 36 are left.

## Where things are

| Folder | What's in it |
|---|---|
| `show/` | `game.py` keeps score, `program.py` builds each night, `lines.py` is everything she says between questions |
| `episodes/shelf/` | her stories, and how she introduces the house puppets |
| `studio/` | the picture: Valentina, the set and the board |
| `index.html`, `rules.html`, `site/` | the website |
| `web/` | the website's leaderboard: one small table and one function on Supabase |
| `tools/` | turns the Blender file and the sounds into what the page uses |

`START_DEMO.bat` on Windows or `./start_demo.sh` plays a whole game with captions and no voices. `npm test` runs the checks.
