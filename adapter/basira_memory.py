"""BasiraMemory — SAWM & Basira production API as a MEME memory system.

ingest_session: each message of the session is written as a dated event (occurred_at = the session timestamp) with
POST /events:batch, then we wait for the job to complete.
retrieve: ONE POST /recall (depth "adaptive") per question; the recalled memories and their dates are the context.
The answer LLM and prompt are MEME's unified ones (not changed). Basira key/space: ~/.config/longmemeval/basira.json.
"""
import json, os, re, time, uuid, threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests
from agents.base import BaseMemorySystem

BASE = "https://basira-api.sawm.io/api/v1/basira"
_CFG = json.loads((Path.home() / ".config/longmemeval/basira.json").read_text())
_lock = threading.Lock(); _stamps = []


def _slot(per_min):
    while True:
        with _lock:
            now = time.monotonic(); _stamps[:] = [t for t in _stamps if now - t < 60]
            if len(_stamps) < per_min: _stamps.append(now); return
        time.sleep(0.5)


def _ts(s):
    m = re.match(r"(\d{4})/(\d{2})/(\d{2}) \(\w+\) (\d{2}):(\d{2})", s or "")
    if not m: return datetime(2023, 1, 1, 12, tzinfo=timezone.utc)
    a, mo, d, h, mi = map(int, m.groups()); return datetime(a, mo, d, h, mi, tzinfo=timezone.utc)


class BasiraMemory(BaseMemorySystem):
    def __init__(self, model=None, api_key=None, internal_model=None, tag="run", **kwargs):
        self._space = _CFG["space_id"]; self._key = _CFG["api_key"]; self._tag = os.environ.get("BASIRA_TAG", tag)
        self._per_min = int(os.environ.get("CALLS_PER_MIN", "30")); self._s = requests.Session()
        self._entity = None; self._n = 0; self._last_retrieved_context = ""; self._log = []

    def _api(self, method, path, body=None):
        for a in range(30):
            _slot(self._per_min)
            try:
                h = {"Authorization": "Bearer " + self._key, "Content-Type": "application/json"}
                if method == "POST": h["Idempotency-Key"] = "meme-" + uuid.uuid4().hex
                r = self._s.request(method, f"{BASE}/spaces/{self._space}{path}", headers=h, data=json.dumps(body) if body is not None else None, timeout=180)
                if r.status_code == 429 or r.status_code >= 500: time.sleep(min(3 * (a + 1), 30)); continue
                if r.status_code >= 400: raise RuntimeError(f"HTTP {r.status_code} {path} {r.text[:150]}")
                return r.json()
            except requests.RequestException:
                time.sleep(min(3 * (a + 1), 30))
        raise RuntimeError(f"retries exhausted {method} {path}")

    def reset(self):
        # the bench key cannot purge: every episode gets a fresh entity (the previous one stays, unused)
        self._entity = None; self._n = 0; self._last_retrieved_context = ""

    def _ensure(self):
        if self._entity is None:
            self._entity = self._api("POST", "/entities", {"entity_type": "personnage", "name": f"meme-basira {self._tag} {uuid.uuid4().hex[:8]}", "description": "MEME benchmark episode (synthetic)"})["entity_id"]

    def ingest_session(self, session):
        self._ensure(); base = _ts(session.get("timestamp")); events = []
        for j, m in enumerate(session["conversation"]):
            c = (m.get("content") or "")[:60000]
            if not c.strip(): continue
            self._n += 1
            events.append({"event_id": f"m{self._n:06d}", "kind": "message", "role": m["role"], "content": c,
                           "occurred_at": (base + timedelta(seconds=j)).isoformat().replace("+00:00", "Z")})
        jobs, cur, size = [], [], 0
        def flush():
            if cur: jobs.append(self._api("POST", "/events:batch", {"entity_id": self._entity, "events": list(cur)})["job_id"])
        for e in events:
            t = len(json.dumps(e, ensure_ascii=False).encode()) + 2
            if cur and (len(cur) >= 100 or size + t > 60000): flush(); cur.clear(); size = 0
            cur.append(e); size += t
        flush()
        for j in jobs:
            for t in range(3000):
                st = self._api("GET", f"/jobs/{j}").get("status")
                if st == "completed": break
                if st == "dead_letter": raise RuntimeError("dead_letter " + j)
                time.sleep(min(1.5 ** min(t, 6), 8))
        return {"events_sent": len(events), "jobs": len(jobs)}

    def retrieve(self, question):
        self._ensure()
        ev = (self._api("POST", "/recall", {"query": question, "entity_id": self._entity, "depth": "adaptive"}).get("evidence")) or []
        ctx = "\n\n".join(f"[Memory {i} | {(p.get('event_time') or '')[:10]}{' | ' + p['role'] if p.get('role') else ''}]\n{p.get('excerpt', '')}" for i, p in enumerate(ev, 1))
        self._last_retrieved_context = ctx or "(no memory)"
        return self._last_retrieved_context

    def get_memory_snapshot(self):
        # a full dump of the memory is not exposed by the API; the evidence recalled for each question is recorded instead
        return {"text": f"(Basira API memory; {self._n} messages written; entity {self._entity}; see retrieved_context per question)"}
