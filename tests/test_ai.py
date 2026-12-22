from hausla import ai, llm


def test_crisis_comes_first():
    for fn, args in ((ai.rights_answer, ("I want to end my life",)), (ai.mentor_chat, ("main apni jaan dena chahti hoon want to die",))):
        a = fn(*args)
        assert a.crisis and "14416" in a.text and "112" in a.text
    a = ai.draft_letter("police", {"facts": "I will kill myself if this goes on"})
    assert a.crisis
    assert "14416" in ai.rights_answer("मैं आत्महत्या करना चाहती हूँ", "hi").text


def test_rights_fallback_matches_guides():
    a = ai.rights_answer("My boss at the office keeps touching me")
    assert a.guides[0] == "posh" and "SHe-Box" in a.text and a.provider == "rules"
    assert ai.match_guides("मेरे पति मुझे मारते हैं")[0] == "dv"
    assert ai.match_guides("school teacher bothers me", "13-17")[0] == "girls"
    assert "dv" not in ai.match_guides("husband beats", "13-17")
    assert ai.match_guides("nothing relevant here") == ["legal_aid"]


def test_letters():
    for kind in ai.LETTERS:
        text = ai.draft_letter(kind, {"name": "Asha", "place": "Pune", "org": "Acme", "facts": "Facts here."}).text
        assert "Asha" in text and ai.LETTER_SUBJECT[kind] in text
    blank = ai.letter_template("posh", {})
    assert "[organisation]" in blank and "[Your name]" in blank


def test_no_ai_when_gate_is_false(monkeypatch):
    monkeypatch.setenv("HAUSLA_AI_OFFLINE", "0")
    called = []
    monkeypatch.setattr(llm, "complete", lambda *a, **k: called.append(1))
    assert ai.mentor_chat("How do I ask for a raise?", allow_cloud=False).provider == "rules"
    assert not called


def test_work_and_business_fallbacks():
    assert len(ai.interview_questions("cashier", "restart")) == 6
    fb = ai.interview_feedback("Tell me about yourself", "I am good.")
    assert "STAR" in fb.text and "number" in fb.text
    assert ai.resume({"name": "Asha", "skills": "Tally", "break_note": "2019-2023 family care"}).text.count("CAREER BREAK") == 1
    assert "tiffin" in ai.business_ideas("I love cooking food").text.lower()
    assert "Mudra" in ai.business_plan({"idea": "tiffins"}).text
    n = ai.negotiate("analyst", 20000, 25000, [{"who": "me", "text": "Hello"}])
    assert "Tip:" in n.text


def test_pollinations_ads_stripped():
    body = "Call 181 and keep proof of every message."
    assert llm.strip_ads(body + "\n\n---\n\n🌸 Ad 🌸 buy stuff") == body
    assert set(llm.ORDER) == set(llm.PROVIDERS) and "openrouter" in llm.ORDER
