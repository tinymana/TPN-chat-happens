# The leaderboard behind the website

One small table and one function on the studio's Supabase project. `supabase/migrations` makes the table, and `supabase/functions/tpn-board` is the only thing that can read or write it.

- The website reads the board. It holds display names and points, and never a YouTube account id.
- The studio PC writes it with a key it makes up itself. The key stays in the show's `.env`. Supabase keeps only a hash.
- A PC can only register while `tpn_desks.claim_until` for `chat` is in the future. It's closed until the show goes on the network.
