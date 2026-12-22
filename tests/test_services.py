import pytest

from hausla import services as s
from tests.conftest import adult

ABOUT = "I have worked in banking for twelve years and love helping women plan their careers and money."


def problem(key, fn, *a, **k):
    with pytest.raises(s.Problem) as e:
        fn(*a, **k)
    assert e.value.key == key


def mentor(db, email="mentor@example.com", teens=True):
    uid, p = adult(db, email, name="Meera Shah")
    s.apply_mentor(db, uid, p, {"field": "finance", "about": ABOUT, "link": "https://linkedin.com/in/meera", "teens": teens, "years": 12})
    s.moderate(db, "mentors", uid, "approve")
    return uid


def test_profile_rules(db):
    uid = s.uid_of("A@Example.com ")
    assert uid == s.uid_of("a@example.com") and len(uid) == 24 and "@" not in uid
    problem("err_band", s.save_profile, db, uid, "Asha", "12-14")
    problem("err_name", s.save_profile, db, uid, "A", "18-25")
    problem("err_contact", s.save_profile, db, uid, "Asha 9876543210", "18-25")
    p = s.save_profile(db, uid, "Asha", "18-25", "Pune")
    assert p["band"] == "18-25" and not p["blocked"]
    assert s.save_profile(db, uid, "Asha K", "26-59")["name"] == "Asha K"


def test_mentor_application_and_approval(db):
    uid, p = adult(db)
    problem("err_link", s.apply_mentor, db, uid, p, {"field": "tech", "about": ABOUT, "link": "http://x"})
    problem("err_field", s.apply_mentor, db, uid, p, {"field": "magic", "about": ABOUT, "link": "https://x"})
    problem("err_about_short", s.apply_mentor, db, uid, p, {"field": "tech", "about": "short", "link": "https://x"})
    problem("err_contact", s.apply_mentor, db, uid, p, {"field": "tech", "about": ABOUT + " mail me a@b.com", "link": "https://x"})
    s.apply_mentor(db, uid, p, {"field": "tech", "about": ABOUT, "link": "https://x"})
    assert s.mentors(db) == []
    s.moderate(db, "mentors", uid, "approve")
    assert [m["uid"] for m in s.mentors(db)] == [uid]
    teen_uid, teen = adult(db, "girl@example.com", band="13-17", name="Riya")
    problem("err_adult_only", s.apply_mentor, db, teen_uid, teen, {"field": "tech", "about": ABOUT, "link": "https://x"})


def test_minor_safety_in_mentoring(db):
    m_adult_only = mentor(db, "m1@example.com", teens=False)
    m_teens = mentor(db, "m2@example.com", teens=True)
    girl, gp = adult(db, "riya@example.com", band="13-17", name="Riya")
    assert [m["uid"] for m in s.mentors(db, for_minor=True)] == [m_teens]
    problem("err_teens_only", s.request_mentor, db, girl, gp, m_adult_only, "I want help choosing science or commerce")
    problem("err_guardian", s.request_mentor, db, girl, gp, m_teens, "I want help choosing science or commerce")
    problem("err_contact", s.request_mentor, db, girl, gp, m_teens, "call me on 9876543210 please about studies", guardian_ok=True)
    r = s.request_mentor(db, girl, gp, m_teens, "I want help choosing science or commerce", guardian_ok=True)
    assert r["minor"] and r["status"] == "pending"
    problem("err_already", s.request_mentor, db, girl, gp, m_teens, "I want help choosing science or commerce", guardian_ok=True)
    problem("err_not_allowed", s.answer_request, db, girl, r["id"], True)
    s.answer_request(db, m_teens, r["id"], True)
    mp = s.profile(db, m_teens)
    problem("err_contact_minor", s.send_message, db, m_teens, mp, r["id"], "WhatsApp me at 98765 43210")
    problem("err_contact_minor", s.send_message, db, m_teens, mp, r["id"], "see wa.me/123")
    s.send_message(db, m_teens, mp, r["id"], "Tell me which subjects you enjoy most.")
    assert len(s.messages(db, girl, r["id"])) == 1
    stranger, _ = adult(db, "x@example.com")
    problem("err_not_allowed", s.messages, db, stranger, r["id"])
    assert s.messages(db, "", r["id"], admin=True)
    s.end_mentorship(db, girl, r["id"])
    problem("err_not_allowed", s.send_message, db, m_teens, mp, r["id"], "hello again")


def test_adult_mentoring_allows_contact_and_limits_requests(db):
    mids = [mentor(db, f"m{i}@example.com") for i in range(4)]
    uid, p = adult(db)
    for m in mids[:3]:
        s.request_mentor(db, uid, p, m, "Help me move from teaching into a tech career")
    problem("err_too_many", s.request_mentor, db, uid, p, mids[3], "Help me move from teaching into a tech career")
    problem("err_own", s.request_mentor, db, mids[0], s.profile(db, mids[0]), mids[0], "Help me move from teaching into tech")
    ms = s.my_mentorships(db, uid)[0]
    s.answer_request(db, ms["mentor"], ms["id"], True)
    s.send_message(db, uid, p, ms["id"], "My email is asha@example.com")


def test_business_and_story_rules(db):
    uid, p = adult(db)
    problem("err_link", s.add_business, db, uid, p, {"name": "Asha Tiffins", "cat": "food", "about": "Home cooked lunch boxes daily",
                                                      "site": "http://x"})
    b = s.add_business(db, uid, p, {"name": "Asha Tiffins", "cat": "food", "about": "Home cooked lunch boxes daily"})
    assert s.businesses(db) == []
    s.moderate(db, "businesses", b["id"], "approve")
    assert s.businesses(db, city="pune")[0]["name"] == "Asha Tiffins"
    assert s.businesses(db, q="tiffin") and not s.businesses(db, cat="tech")
    girl, gp = adult(db, "riya@example.com", band="13-17", name="Riya Singh")
    problem("err_adult_only", s.add_business, db, girl, gp, {"name": "Riya Art", "cat": "crafts", "about": "Hand painted cards"})
    body = "I was the first girl in my village to finish school, and now I teach thirty children every single evening."
    st_ = s.add_story(db, girl, gp, {"title": "My school", "body": body, "cat": "study", "anon": False})
    assert st_["by"] == "" and st_["status"] == "pending"
    named = s.add_story(db, uid, p, {"title": "My shop", "body": body, "cat": "business", "anon": False})
    assert named["by"] == "Asha"
    flagged = s.add_story(db, uid, p, {"title": "Hard days", "body": body + " Some nights I wanted to end my life.", "cat": "health"})
    assert flagged["flagged"]
    problem("err_contact", s.add_story, db, uid, p, {"title": "Call me", "body": body + " 9876543210", "cat": "other"})
    s.moderate(db, "stories", named["id"], "approve")
    assert s.cheer(db, girl, named["id"]) == 1 and s.cheer(db, girl, named["id"]) == 1


def test_reviews_are_anonymous_and_moderated(db):
    uid, p = adult(db)
    form = {"company": "Acme Pvt Ltd", "safety": 2, "pay": 3, "leave": 4, "respect": 5, "text": "No crèche for mothers."}
    r = s.add_review(db, uid, p, form)
    assert r["author"] != uid and "Asha" not in str(r)
    problem("err_already", s.add_review, db, uid, p, form | {"company": "ACME private limited"})
    problem("err_review_names", s.add_review, db, *adult(db, "b@example.com"), form | {"text": "Mr. Sharma touches staff"})
    problem("err_scores", s.add_review, db, *adult(db, "c@example.com"), form | {"pay": 9})
    c = s.company_scores(db)[0]
    assert c["count"] == 1 and c["overall"] == 3.5 and c["comments"] == []
    s.moderate(db, "reviews", r["id"], "approve")
    assert s.company_scores(db, "acme")[0]["comments"][0]["text"] == "No crèche for mothers."


def test_reports_hide_and_admin(db):
    uid, p = adult(db)
    body = "A long enough story about how I opened my first bank account at sixty and learnt UPI with my granddaughter."
    story = s.add_story(db, uid, p, {"title": "At sixty", "body": body, "cat": "courage"})
    s.moderate(db, "stories", story["id"], "approve")
    for i in range(3):
        s.report(db, s.uid_of(f"r{i}@x.com"), "stories", story["id"], "spam")
    assert s.stories(db) == []
    problem("err_already", s.report, db, s.uid_of("r0@x.com"), "stories", story["id"])
    assert len(s.queues(db)["reports"]) == 3
    s.moderate(db, "stories", story["id"], "unhide")
    assert s.stories(db) and s.queues(db)["reports"] == []
    s.block_user(db, uid)
    problem("err_blocked", s.add_story, db, uid, s.profile(db, uid), {"title": "Again", "body": body, "cat": "courage"})
    problem("err_not_allowed", s.moderate, db, "stories", story["id"], "explode")


def test_feedback_impact_and_delete(db):
    uid, p = adult(db)
    problem("err_empty", s.add_feedback, db, uid, 0, "")
    s.add_feedback(db, uid, 5, "Loved the scheme finder")
    s.bump(db, "ai", 2)
    s.bump(db, "ai")
    m = mentor(db)
    r = s.request_mentor(db, uid, p, m, "Please guide me on returning to work")
    s.answer_request(db, m, r["id"], True)
    s.send_message(db, uid, p, r["id"], "Thank you for accepting")
    s.add_review(db, uid, p, {"company": "Acme", "safety": 5, "pay": 5, "leave": 5, "respect": 5})
    i = s.impact(db)
    assert i["ai_helps"] == 3 and i["mentors"] == 1 and i["mentorships"] == 1 and i["members"] == 2
    gone = s.delete_my_data(db, uid)
    assert gone == 5
    assert s.profile(db, uid) is None and not db.where("messages", **{"from": uid}) and not db.where("reviews", owner=uid)
