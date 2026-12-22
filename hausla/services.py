"""Community rules: profiles with an age band, verified mentors, mentorships and their
messages, the women-led business directory, stories, anonymous workplace reviews,
reports, feedback, admin moderation, impact counts and 'delete my data'.

Safety rules that hold everywhere:
- Under-18s (age band 13-17) never share contact details: phone numbers, emails and links
  are refused in their mentorship messages, and they can only ask mentors who chose to
  mentor teenagers, after confirming a parent or guardian knows.
- Business listings and workplace reviews are for adults only.
- Stories are shown only after the admin approves them; anything reported three times is
  hidden until the admin looks.
- Abuse reports and safety plans are never stored."""

from __future__ import annotations

import hashlib
import re
from collections import Counter

from .store import now_iso

AGE_BANDS = ("13-17", "18-25", "26-59", "60+")
FIELDS = ("tech", "business", "finance", "health", "education", "law", "government", "arts", "science", "skills",
          "sports", "other")
BUSINESS_CATS = ("food", "tailoring", "beauty", "crafts", "farming", "retail", "services", "tech", "health", "education",
                 "other")
STORY_CATS = ("courage", "work", "study", "business", "health", "family", "other")
REVIEW_KEYS = ("safety", "pay", "leave", "respect")
REPORT_HIDE_AT = 3
MAX_OPEN_REQUESTS = 3

PHONE = re.compile(r"\d(?:[\s.-]?\d){9,}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
LINK = re.compile(r"(?:https?://|www\.|wa\.me|t\.me|instagram\.com|snapchat|telegram)", re.I)
CRISIS = re.compile(r"(suicide|kill myself|end my life|want to die|self[- ]harm|hurt myself|"
                    r"आत्महत्या|मरना चाहती|ख़ुद को मार|خودکشی|مرنا چاہتی|خود کو مار)", re.I)


class Problem(Exception):
    """A rule was broken; `key` is the interface text explaining it."""

    def __init__(self, key: str):
        super().__init__(key)
        self.key = key


def uid_of(email: str) -> str:
    """Users are stored under a hash of their Google email, never the email itself."""
    return hashlib.sha256(("hausla:" + (email or "").strip().lower()).encode()).hexdigest()[:24]


def clean(text: str, limit: int) -> str:
    return re.sub(r"[ \t]+", " ", (text or "").strip())[:limit]


def has_contact(text: str) -> bool:
    return bool(PHONE.search(text or "") or EMAIL.search(text or "") or LINK.search(text or ""))


def crisis(text: str) -> bool:
    return bool(CRISIS.search(text or ""))


# ------------------------------------------------------------------ profiles
def profile(store, uid: str) -> dict | None:
    return store.get("users", uid)


def save_profile(store, uid: str, name: str, band: str, city: str = "", lang: str = "en") -> dict:
    if band not in AGE_BANDS:
        raise Problem("err_band")
    name = clean(name, 40)
    if len(name) < 2:
        raise Problem("err_name")
    if has_contact(name):
        raise Problem("err_contact")
    row = {"name": name, "band": band, "city": clean(city, 40), "lang": lang, "updated": now_iso()}
    if store.get("users", uid):
        return store.update("users", uid, **row)
    return store.insert("users", row | {"blocked": False}, doc_id=uid)


def is_minor(p: dict | None) -> bool:
    return bool(p) and p.get("band") == "13-17"


def blocked(p: dict | None) -> bool:
    return bool(p) and bool(p.get("blocked"))


def _need(p: dict | None, adult: bool = False) -> None:
    if not p:
        raise Problem("err_profile")
    if blocked(p):
        raise Problem("err_blocked")
    if adult and is_minor(p):
        raise Problem("err_adult_only")


# ------------------------------------------------------------------ mentors
def apply_mentor(store, uid: str, p: dict, form: dict) -> dict:
    _need(p, adult=True)
    link = clean(form.get("link", ""), 200)
    if not re.match(r"https://", link):
        raise Problem("err_link")
    field = form.get("field", "")
    if field not in FIELDS:
        raise Problem("err_field")
    about = clean(form.get("about", ""), 800)
    if len(about) < 40:
        raise Problem("err_about_short")
    if PHONE.search(about) or EMAIL.search(about):
        raise Problem("err_contact")
    try:
        years = max(0, min(60, int(form.get("years") or 0)))
    except (TypeError, ValueError):
        years = 0
    row = {"uid": uid, "name": p["name"], "city": p.get("city", ""), "field": field, "role": clean(form.get("role", ""), 80),
           "years": years, "langs": clean(form.get("langs", ""), 60), "about": about, "link": link,
           "teens": bool(form.get("teens")), "status": "pending", "updated": now_iso()}
    old = store.get("mentors", uid)
    if old:
        return store.update("mentors", uid, **row)
    return store.insert("mentors", row, doc_id=uid)


def mentors(store, field: str | None = None, for_minor: bool = False) -> list[dict]:
    rows = [m for m in store.where("mentors", status="approved") if not m.get("hidden")]
    if field:
        rows = [m for m in rows if m["field"] == field]
    if for_minor:
        rows = [m for m in rows if m.get("teens")]
    return rows


def request_mentor(store, uid: str, p: dict, mentor_id: str, goal: str, guardian_ok: bool = False) -> dict:
    _need(p)
    m = store.get("mentors", mentor_id)
    if not m or m.get("status") != "approved":
        raise Problem("err_not_found")
    if m["uid"] == uid:
        raise Problem("err_own")
    if is_minor(p):
        if not m.get("teens"):
            raise Problem("err_teens_only")
        if not guardian_ok:
            raise Problem("err_guardian")
    goal = clean(goal, 600)
    if len(goal) < 15:
        raise Problem("err_goal_short")
    if is_minor(p) and has_contact(goal):
        raise Problem("err_contact")
    mine = [r for r in store.where("mentorships", mentee=uid) if r["status"] in ("pending", "active")]
    if any(r["mentor"] == mentor_id for r in mine):
        raise Problem("err_already")
    if len([r for r in mine if r["status"] == "pending"]) >= MAX_OPEN_REQUESTS:
        raise Problem("err_too_many")
    return store.insert("mentorships", {"mentor": mentor_id, "mentee": uid, "mentee_name": p["name"],
                                        "mentor_name": m["name"], "minor": is_minor(p), "goal": goal,
                                        "status": "pending", "updated": now_iso()})


def my_mentorships(store, uid: str) -> list[dict]:
    rows = store.where("mentorships", mentee=uid) + store.where("mentorships", mentor=uid)
    return sorted(rows, key=lambda r: r.get("updated", ""), reverse=True)


def answer_request(store, uid: str, ms_id: str, accept: bool) -> dict:
    r = store.get("mentorships", ms_id)
    if not r or r["mentor"] != uid or r["status"] != "pending":
        raise Problem("err_not_allowed")
    return store.update("mentorships", ms_id, status="active" if accept else "declined", updated=now_iso())


def end_mentorship(store, uid: str, ms_id: str) -> dict:
    r = store.get("mentorships", ms_id)
    if not r or uid not in (r["mentor"], r["mentee"]):
        raise Problem("err_not_allowed")
    return store.update("mentorships", ms_id, status="ended", updated=now_iso())


def send_message(store, uid: str, p: dict, ms_id: str, text: str) -> dict:
    _need(p)
    r = store.get("mentorships", ms_id)
    if not r or uid not in (r["mentor"], r["mentee"]) or r["status"] != "active":
        raise Problem("err_not_allowed")
    text = clean(text, 1200)
    if not text:
        raise Problem("err_empty")
    if r.get("minor") and has_contact(text):
        raise Problem("err_contact_minor")
    store.update("mentorships", ms_id, updated=now_iso())
    return store.insert("messages", {"ms": ms_id, "from": uid, "name": p["name"], "text": text})


def messages(store, uid: str, ms_id: str, admin: bool = False) -> list[dict]:
    r = store.get("mentorships", ms_id)
    if not r or not (admin or uid in (r["mentor"], r["mentee"])):
        raise Problem("err_not_allowed")
    return sorted(store.where("messages", ms=ms_id), key=lambda m: m.get("created", ""))


# ------------------------------------------------------------------ businesses
def add_business(store, uid: str, p: dict, form: dict) -> dict:
    _need(p, adult=True)
    name = clean(form.get("name", ""), 80)
    if len(name) < 3:
        raise Problem("err_name")
    if form.get("cat") not in BUSINESS_CATS:
        raise Problem("err_field")
    about = clean(form.get("about", ""), 600)
    if len(about) < 20:
        raise Problem("err_about_short")
    site = clean(form.get("site", ""), 200)
    if site and not site.startswith("https://"):
        raise Problem("err_link")
    return store.insert("businesses", {"uid": uid, "owner": p["name"], "name": name, "cat": form["cat"],
                                       "city": clean(form.get("city", "") or p.get("city", ""), 40), "about": about,
                                       "contact": clean(form.get("contact", ""), 80), "site": site,
                                       "online": bool(form.get("online")), "status": "pending"})


def businesses(store, cat: str | None = None, city: str = "", q: str = "") -> list[dict]:
    rows = [b for b in store.where("businesses", status="approved") if not b.get("hidden")]
    if cat:
        rows = [b for b in rows if b["cat"] == cat]
    if city:
        rows = [b for b in rows if city.lower() in (b.get("city") or "").lower() or b.get("online")]
    if q:
        ql = q.lower()
        rows = [b for b in rows if ql in (b["name"] + " " + b["about"]).lower()]
    return rows


# ------------------------------------------------------------------ stories
def add_story(store, uid: str, p: dict, form: dict) -> dict:
    _need(p)
    title = clean(form.get("title", ""), 100)
    body = clean(form.get("body", ""), 4000)
    if len(title) < 5:
        raise Problem("err_title")
    if len(body) < 80:
        raise Problem("err_story_short")
    if has_contact(title + " " + body):
        raise Problem("err_contact")
    if form.get("cat") not in STORY_CATS:
        raise Problem("err_field")
    anon = bool(form.get("anon")) or is_minor(p)
    shown = "" if anon else p["name"].split()[0]
    return store.insert("stories", {"uid": uid, "by": shown, "band": p["band"], "title": title, "body": body,
                                    "cat": form["cat"], "status": "pending", "flagged": crisis(body), "cheers": 0})


def stories(store, cat: str | None = None) -> list[dict]:
    rows = [s for s in store.where("stories", status="approved") if not s.get("hidden")]
    return [s for s in rows if not cat or s["cat"] == cat]


def cheer(store, uid: str, story_id: str) -> int:
    s = store.get("stories", story_id)
    if not s or s.get("status") != "approved":
        raise Problem("err_not_found")
    by = set(s.get("cheered_by", []))
    if uid in by:
        return s.get("cheers", 0)
    by.add(uid)
    store.update("stories", story_id, cheers=len(by), cheered_by=sorted(by))
    return len(by)


# ------------------------------------------------------------------ anonymous workplace reviews
def company_key(name: str) -> str:
    name = re.sub(r"\b(pvt|private|ltd|limited|llp|inc|india|co|company)\b\.?", " ", (name or "").lower())
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")[:60]


def add_review(store, uid: str, p: dict, form: dict) -> dict:
    _need(p, adult=True)
    company = clean(form.get("company", ""), 80)
    key = company_key(company)
    if len(key) < 2:
        raise Problem("err_company")
    scores = {}
    for k in REVIEW_KEYS:
        try:
            v = int(form.get(k))
        except (TypeError, ValueError):
            raise Problem("err_scores") from None
        if not 1 <= v <= 5:
            raise Problem("err_scores")
        scores[k] = v
    text = clean(form.get("text", ""), 800)
    if text and (has_contact(text) or re.search(r"\b(?:[Mm]rs?|[Mm]s|[Ss]ir|[Mm]adam|[Mm]a'am)\.?\s+[A-Z][a-z]+", text)):
        raise Problem("err_review_names")
    author = hashlib.sha256((uid + ":" + key).encode()).hexdigest()[:20]
    if store.where("reviews", author=author):
        raise Problem("err_already")
    return store.insert("reviews", {"author": author, "owner": uid, "company": company, "key": key,
                                    "city": clean(form.get("city", ""), 40), "role": clean(form.get("role", ""), 40),
                                    "scores": scores, "text": text, "text_ok": not text, "status": "live"})


def company_scores(store, q: str = "") -> list[dict]:
    """Average scores per company. Written comments appear only after the admin approves them."""
    groups: dict[str, list[dict]] = {}
    for r in store.where("reviews", status="live"):
        if r.get("hidden"):
            continue
        groups.setdefault(r["key"], []).append(r)
    out = []
    for key, rows in groups.items():
        name = Counter(r["company"] for r in rows).most_common(1)[0][0]
        if q and q.lower() not in name.lower():
            continue
        avg = {k: round(sum(r["scores"][k] for r in rows) / len(rows), 1) for k in REVIEW_KEYS}
        out.append({"key": key, "company": name, "count": len(rows), "avg": avg,
                    "overall": round(sum(avg.values()) / len(avg), 1),
                    "comments": [{"id": r["id"], "text": r["text"], "role": r.get("role", ""), "city": r.get("city", "")}
                                 for r in rows if r.get("text") and r.get("text_ok")]})
    out.sort(key=lambda c: (-c["count"], c["company"]))
    return out


# ------------------------------------------------------------------ reports, feedback, moderation
REPORTABLE = ("stories", "businesses", "reviews", "messages", "mentors")


def report(store, uid: str, coll: str, item_id: str, reason: str = "") -> dict:
    if coll not in REPORTABLE or not store.get(coll, item_id):
        raise Problem("err_not_found")
    if store.where("reports", target=coll, item=item_id, by=uid):
        raise Problem("err_already")
    row = store.insert("reports", {"target": coll, "item": item_id, "by": uid, "reason": clean(reason, 300), "status": "open"})
    if len(store.where("reports", target=coll, item=item_id)) >= REPORT_HIDE_AT:
        store.update(coll, item_id, hidden=True)
    return row


def add_feedback(store, uid: str | None, rating: int, text: str, lang: str = "en") -> dict:
    text = clean(text, 1500)
    if not text and not rating:
        raise Problem("err_empty")
    return store.insert("feedback", {"by": uid or "", "rating": max(0, min(5, int(rating or 0))), "text": text,
                                     "lang": lang, "status": "open"})


def queues(store) -> dict:
    return {"mentors": store.where("mentors", status="pending"),
            "businesses": store.where("businesses", status="pending"),
            "stories": store.where("stories", status="pending"),
            "comments": [r for r in store.where("reviews", status="live") if r.get("text") and not r.get("text_ok")],
            "reports": store.where("reports", status="open"),
            "feedback": store.where("feedback", status="open")}


def moderate(store, coll: str, item_id: str, action: str) -> None:
    """approve / reject an item, keep or hide a reported one, or approve a review comment."""
    if action == "approve":
        if coll == "reviews":
            store.update(coll, item_id, text_ok=True)
        else:
            store.update(coll, item_id, status="approved", hidden=False)
    elif action == "reject":
        if coll == "reviews":
            store.update(coll, item_id, text="", text_ok=True)
        else:
            store.update(coll, item_id, status="rejected")
    elif action == "hide":
        store.update(coll, item_id, hidden=True)
    elif action == "unhide":
        store.update(coll, item_id, hidden=False)
    else:
        raise Problem("err_not_allowed")
    for r in store.where("reports", target=coll, item=item_id):
        store.update("reports", r["id"], status="done")


def close_item(store, coll: str, item_id: str) -> None:
    store.update(coll, item_id, status="done")


def block_user(store, uid: str, on: bool = True) -> None:
    if store.get("users", uid):
        store.update("users", uid, blocked=on)


# ------------------------------------------------------------------ counters and impact
def bump(store, name: str, n: int = 1) -> None:
    row = store.get("meta", "counters") or {}
    count = int(row.get(name, 0)) + n
    if row:
        store.update("meta", "counters", **{name: count})
    else:
        store.insert("meta", {name: count}, doc_id="counters")


def impact(store) -> dict:
    c = store.get("meta", "counters") or {}
    return {"mentors": len(store.where("mentors", status="approved")),
            "mentorships": len([m for m in store.all("mentorships") if m["status"] in ("active", "ended")]),
            "businesses": len(store.where("businesses", status="approved")),
            "stories": len(store.where("stories", status="approved")),
            "reviews": len(store.where("reviews", status="live")),
            "companies": len({r["key"] for r in store.where("reviews", status="live")}),
            "ai_helps": int(c.get("ai", 0)), "letters": int(c.get("letters", 0)),
            "members": len(store.all("users"))}


# ------------------------------------------------------------------ delete my data
def delete_my_data(store, uid: str) -> int:
    """Remove everything this person added: profile, mentor profile, requests and messages,
    listings, stories, reviews, reports and feedback. Returns how many records went."""
    gone = 0
    for coll, field in (("mentorships", "mentee"), ("mentorships", "mentor"), ("messages", "from"),
                        ("businesses", "uid"), ("stories", "uid"), ("reviews", "owner"), ("reports", "by"),
                        ("feedback", "by")):
        for r in store.where(coll, **{field: uid}):
            store.delete(coll, r["id"])
            gone += 1
    for coll in ("mentors", "users"):
        if store.get(coll, uid):
            store.delete(coll, uid)
            gone += 1
    return gone
