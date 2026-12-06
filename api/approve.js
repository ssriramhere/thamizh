// GET    /api/approve?key=kural-1      {approved: true|false}
// POST   /api/approve  {key}           marks the AI translation human-approved
// DELETE /api/approve  {key}           takes an approval back (the page only offers this
//                                      to the browser that gave it)
// Approvals live in Upstash: the set th:approve:keys, and a log th:approve:log of
// "time action key ip-hash" lines so any approval can be traced and undone by hand.

const crypto = require("crypto");
const URL_ = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
const TOKEN = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;
const PER_IP_PER_HOUR = 60;
const KEY = /^[a-z_]+-\d{1,4}$/;

async function redis(commands) {
  const r = await fetch(`${URL_}/pipeline`, {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify(commands),
  });
  if (!r.ok) throw new Error(`redis ${r.status}`);
  return (await r.json()).map((x) => x.result);
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  try {
    if (req.method === "GET") {
      const key = String((req.query && req.query.key) || "");
      if (!KEY.test(key)) return res.status(400).json({ approved: false });
      const [hit] = await redis([["SISMEMBER", "th:approve:keys", key]]);
      return res.status(200).json({ approved: Number(hit) === 1 });
    }
    if (req.method !== "POST" && req.method !== "DELETE") return res.status(405).end();
    let b = req.body;
    if (typeof b === "string") { try { b = JSON.parse(b); } catch (e) { b = {}; } }
    const key = String((b && b.key) || "");
    if (!KEY.test(key)) return res.status(400).end();
    const ip = (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "unknown";
    const [hits] = await redis([["INCR", `th:approve:ip:${ip}`], ["EXPIRE", `th:approve:ip:${ip}`, 3600]]);
    if (hits > PER_IP_PER_HOUR) return res.status(429).end();
    const who = crypto.createHash("sha256").update(ip).digest("hex").slice(0, 10);
    const add = req.method === "POST";
    await redis([
      [add ? "SADD" : "SREM", "th:approve:keys", key],
      ["LPUSH", "th:approve:log", `${new Date().toISOString()} ${add ? "approve" : "undo"} ${key} ${who}`],
    ]);
    return res.status(200).json({ approved: add });
  } catch (e) {
    return res.status(503).json({ error: "unavailable" });
  }
};
