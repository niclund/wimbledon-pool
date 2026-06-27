import os, json, sqlite3, threading
from flask import Flask, request, jsonify, send_from_directory, abort

DB_PATH = os.environ.get("DB_PATH", "data/pool.db")
POOL_PASSWORD = os.environ.get("POOL_PASSWORD", "")        # optional gate for whole pool
ADMIN_KEY = os.environ.get("ADMIN_KEY", "wimbledon2026")   # needed to enter results
PLAYERS = ["Nic", "Morten", "Dennis", "Thore"]

os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
_lock = threading.Lock()

def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

with db() as _c:
    _c.execute("CREATE TABLE IF NOT EXISTS kv(key TEXT PRIMARY KEY, value TEXT)")

def kv_get(key):
    with db() as c:
        r = c.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
        return json.loads(r["value"]) if r else None

def kv_put(key, val):
    with _lock, db() as c:
        c.execute(
            "INSERT INTO kv(key,value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, json.dumps(val)),
        )

def check_pool():
    if POOL_PASSWORD and request.headers.get("X-Pool-Key", "") != POOL_PASSWORD:
        abort(401)

def clean_gid(v):
    try:
        n = int(v)
        return n if 0 <= n <= 127 else None
    except (TypeError, ValueError):
        return None

def clean_bracket(d):
    def arr(x, n):
        x = x if isinstance(x, list) else []
        out = [clean_gid(v) for v in x][:n]
        return out + [None] * (n - len(out))
    return {"qf": arr(d.get("qf"), 8), "sf": arr(d.get("sf"), 4),
            "fin": arr(d.get("fin"), 2), "champ": clean_gid(d.get("champ"))}

app = Flask(__name__, static_folder=None)

@app.route("/")
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")

@app.route("/api/state")
def state():
    check_pool()
    picks = {p: (kv_get("picks:" + p) or {}) for p in PLAYERS}
    return jsonify(picks=picks, results=(kv_get("results") or {}), players=PLAYERS)

@app.route("/api/picks", methods=["POST"])
def picks():
    check_pool()
    d = request.get_json(force=True, silent=True) or {}
    who = d.get("who")
    if who not in PLAYERS:
        abort(400)
    kv_put("picks:" + who, clean_bracket(d))
    return jsonify(ok=True)

@app.route("/api/results", methods=["POST"])
def results():
    check_pool()
    d = request.get_json(force=True, silent=True) or {}
    if d.get("key", "") != ADMIN_KEY:
        abort(403)
    kv_put("results", clean_bracket(d))
    return jsonify(ok=True)

@app.route("/healthz")
def healthz():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
