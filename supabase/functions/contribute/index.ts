// @ts-nocheck
// ═══════════════════════════════════════════════════════════
// PH — "contribute" edge function (public)
// Lets people who were at a session add credits with the session code.
//   POST { action: "check", code }                       → { ok, session, label }
//   POST { action: "submit", code, you, crew, project, link, website }
//        you  = { handle, role }   crew = [{ handle, role }, …] (max 10)
//        website = honeypot (must be empty)
// Everything is saved as "pending" until the team approves it in Studio Room.
// ═══════════════════════════════════════════════════════════
import { createClient } from "npm:@supabase/supabase-js@2";

const ROLES = ["Model", "Photographer", "Videographer", "Stylist", "Hair & MUA", "Director", "Creative", "Assistant", "Other"];
const MAX_CREW = 10;
const MAX_ROWS_PER_HOUR = 40; // per device/network

const db = createClient(Deno.env.get("SUPABASE_URL"), Deno.env.get("SUPABASE_SERVICE_ROLE_KEY"), { auth: { persistSession: false } });
const SALT = Deno.env.get("PH_WEBHOOK_SECRET") || "ph";

const ALLOWED = [/^https:\/\/(www\.)?practisehours\.com$/, /^https:\/\/[a-z0-9-]+\.vercel\.app$/, /^http:\/\/localhost(:\d+)?$/];
function cors(origin) {
  const ok = origin && ALLOWED.some((r) => r.test(origin));
  return {
    "Access-Control-Allow-Origin": ok ? origin : "https://practisehours.com",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type, apikey, authorization, x-client-info",
    "Vary": "Origin",
  };
}
const json = (body, status, h) => new Response(JSON.stringify(body), { status, headers: { ...h, "Content-Type": "application/json" } });

export function cleanHandle(v) {
  let h = String(v || "").trim().toLowerCase();
  const m = h.match(/instagram\.com\/([a-z0-9._]+)/);
  if (m) h = m[1];
  h = h.replace(/^@+/, "").replace(/\/+$/, "");
  return /^[a-z0-9._]{1,30}$/.test(h) ? h : null;
}
const cleanCode = (v) => String(v || "").trim().toUpperCase().replace(/\s+/g, "");
const cleanText = (v, n) => { const t = String(v || "").replace(/[\u0000-\u001f]/g, " ").trim(); return t ? t.slice(0, n) : null; };
function cleanLink(v) {
  const t = String(v || "").trim();
  if (!t) return null;
  try { const u = new URL(/^https?:\/\//i.test(t) ? t : "https://" + t); return u.protocol === "https:" || u.protocol === "http:" ? u.href.slice(0, 300) : null; } catch (_) { return null; }
}
async function sha(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
}
async function findCode(code) {
  if (!/^[A-Z0-9-]{4,24}$/.test(code)) return null;
  const { data } = await db.from("session_codes").select("code, session, label, expires_at, active").eq("code", code).maybeSingle();
  if (!data || !data.active || new Date(data.expires_at) < new Date()) return null;
  return data;
}

Deno.serve(async (req) => {
  const h = cors(req.headers.get("origin"));
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return json({ ok: false, error: "Use POST" }, 405, h);
  let p = {};
  try { p = await req.json(); } catch (_) { return json({ ok: false, error: "Bad request" }, 400, h); }

  const code = await findCode(cleanCode(p.code));
  if (!code) return json({ ok: false, error: "That code isn't valid or has expired." }, 200, h);
  if (p.action === "check") return json({ ok: true, session: code.session, label: code.label }, 200, h);
  if (p.action !== "submit") return json({ ok: false, error: "Unknown action" }, 400, h);

  if (p.website) return json({ ok: true, session: code.session, added: 0 }, 200, h); // bot honeypot: pretend success

  const me = cleanHandle(p.you && p.you.handle);
  const myRole = p.you && p.you.role;
  if (!me) return json({ ok: false, error: "Check your Instagram handle: letters, numbers, dots and underscores only." }, 200, h);
  if (!ROLES.includes(myRole)) return json({ ok: false, error: "Pick your role." }, 200, h);

  const crew = [];
  for (const c of Array.isArray(p.crew) ? p.crew.slice(0, MAX_CREW) : []) {
    const handle = cleanHandle(c && c.handle);
    if (!handle && !(c && String(c.handle || "").trim())) continue; // empty row
    if (!handle) return json({ ok: false, error: `"${String(c.handle).slice(0, 40)}" doesn't look like an Instagram handle.` }, 200, h);
    if (!ROLES.includes(c.role)) return json({ ok: false, error: `Pick a role for @${handle}.` }, 200, h);
    if (handle === me && c.role === myRole) continue;
    if (!crew.some((x) => x.handle === handle && x.role === c.role)) crew.push({ handle, role: c.role });
  }

  const ip = (req.headers.get("x-forwarded-for") || "").split(",")[0].trim() || "unknown";
  const ipHash = await sha(SALT + "|" + ip);
  const since = new Date(Date.now() - 3600e3).toISOString();
  const { count } = await db.from("contributions").select("id", { count: "exact", head: true }).eq("ip_hash", ipHash).gte("created_at", since);
  if ((count || 0) + 1 + crew.length > MAX_ROWS_PER_HOUR) return json({ ok: false, error: "Too many submissions from here. Try again in an hour." }, 429, h);

  // Skip anyone already credited (pending or approved) with the same role on this session
  const all = [{ handle: me, role: myRole }, ...crew];
  const { data: existing } = await db.from("contributions").select("handle, role, status").eq("session", code.session).in("handle", all.map((x) => x.handle)).neq("status", "rejected");
  const seen = new Set((existing || []).map((x) => x.handle + "|" + x.role));

  const crewId = crypto.randomUUID();
  const project = cleanText(p.project, 80);
  const link = cleanLink(p.link);
  const rows = [
    { session: code.session, crew_id: crewId, handle: me, role: myRole, added_by: me, is_self: true, project, link, ip_hash: ipHash },
    ...crew.map((c) => ({ session: code.session, crew_id: crewId, handle: c.handle, role: c.role, added_by: me, is_self: false, project, link, ip_hash: ipHash })),
  ].filter((r) => !seen.has(r.handle + "|" + r.role));
  if (!rows.length) return json({ ok: true, session: code.session, added: 0, note: "You're all already on the credits list." }, 200, h);

  // One insert = one statement = one team notification (statement-level trigger)
  const { error } = await db.from("contributions").insert(rows);
  if (error) { console.error(error); return json({ ok: false, error: "Couldn't save that. Try again in a minute." }, 500, h); }
  return json({ ok: true, session: code.session, added: rows.length }, 200, h);
});
