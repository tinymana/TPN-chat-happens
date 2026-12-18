// The Chat Happens! leaderboard.
//   GET                           anybody: the board as it stands
//   POST + x-show + x-show-key    the studio PC: a new board
// The PC makes up its own key. The first call before tpn_desks.claim_until registers it (as a hash), and from then on only that key works.
import { createClient } from "npm:@supabase/supabase-js@2";
const SECRET = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, db = createClient(Deno.env.get("SUPABASE_URL")!, SECRET);
const hash = async (s: string) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(SECRET + "|" + s)))].map((b) => b.toString(16).padStart(2, "0")).join("");
const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type" }, say = (status: number, body: unknown, more = {}) => new Response(JSON.stringify(body), { status, headers: { ...cors, "content-type": "application/json", ...more } });
const str = (x: unknown, n: number) => String(x ?? "").replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, n), num = (x: unknown) => Math.max(0, Math.min(1e7, Math.round(Number(x) || 0))), list = (x: unknown, n: number) => (Array.isArray(x) ? x : []).slice(0, n);
Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  if (req.method === "GET") { const { data } = await db.from("tpn_boards").select("body,updated_at").eq("show", "chat").maybeSingle(); return say(200, data ? { ...data.body, updated: data.updated_at } : { phase: "soon" }, { "cache-control": "public, max-age=30" }); }
  if (req.method !== "POST") return say(405, { error: "no" });
  const key = req.headers.get("x-show-key") ?? ""; if (req.headers.get("x-show") !== "chat" || !/^[\w-]{40,100}$/.test(key)) return say(403, { error: "no" });
  const mine = await hash("desk|" + key), now = new Date().toISOString(), { data: desk } = await db.from("tpn_desks").select("key_hash").eq("show", "chat").maybeSingle(); if (!desk) return say(403, { error: "no" });
  if (!desk.key_hash) { const { data: won } = await db.from("tpn_desks").update({ key_hash: mine, claimed_at: now, seen_at: now }).eq("show", "chat").is("key_hash", null).gt("claim_until", now).select("show"); if (!won?.length) return say(403, { error: "no" }); }
  else if (desk.key_hash !== mine) return say(403, { error: "no" });
  else await db.from("tpn_desks").update({ seen_at: now }).eq("show", "chat");
  let d: Record<string, unknown>; try { d = JSON.parse((await req.text()).slice(0, 30000)); if (!d || typeof d !== "object") throw 0; } catch { return say(400, { error: "not a board" }); }
  const body = { phase: ["rehearsal", "season", "playoff", "party"].includes(String(d.phase)) ? d.phase : "rehearsal", season: /^\d{4}-\d\d$/.test(String(d.season)) ? d.season : "", left: num(d.left),
    month: list(d.month, 25).map((r) => ({ name: str(r?.name, 40), pts: num(r?.pts), right: num(r?.right), ...(/^[a-z]{2,10}$/.test(String(r?.house)) ? { house: r.house } : {}) })), winners: list(d.winners, 24).map((r) => ({ season: str(r?.season, 7), name: str(r?.name, 40), pts: num(r?.pts) })) };
  const { error } = await db.from("tpn_boards").upsert({ show: "chat", body, updated_at: now }); return error ? say(500, { error: "try again" }) : say(200, { ok: true });
});
