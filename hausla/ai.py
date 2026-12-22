"""AI helpers: rights explainer, letter and complaint drafter, resume coach, interview
practice, business plan and idea helper, pay negotiation practice and the AI mentor.

Every helper:
- checks for crisis words first and, if found, returns helplines instead of an AI answer;
- tries the free AI chain (llm.complete) and falls back to built-in answers, so it always replies;
- writes for a teenager more simply and safely when the age band is 13-17."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import content, llm, services

LANG_NAME = {"en": "English", "hi": "Hindi (Devanagari script)", "ur": "Urdu (Nastaliq script)"}


@dataclass
class Answer:
    text: str
    provider: str = "rules"
    crisis: bool = False
    guides: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def _base(lang: str, band: str | None) -> str:
    who = ("The user is a girl aged 13 to 17: use simple words, be warm, never discuss anything sexual in detail, "
           "and encourage her to involve a trusted adult. " if band == "13-17" else
           "The user may be an older woman: be respectful and clear. " if band == "60+" else "")
    return (f"You are Hausla, a kind, practical helper for women and girls in India, made by Ibtidaa Tech. {who}"
            f"Reply in {LANG_NAME.get(lang, 'English')}. Use short paragraphs or short numbered steps, plain text, no markdown "
            "headings, no tables. Be accurate about Indian law and schemes as of 2026: the Bharatiya Nyaya Sanhita (BNS) and "
            "BNSS replaced the IPC and CrPC on 1 July 2024, and the four labour codes are in force from 21 November 2025. "
            "If you are not sure of a fact, say so. You are not a lawyer; suggest free legal aid (15100) for a case. "
            "If anyone is in danger, put 112 first.")


def _accept(min_len: int = 60):
    return lambda text: len(text.strip()) >= min_len


def _clean(text: str) -> str:
    text = re.sub(r"^\s*#{1,6}\s*", "", text or "", flags=re.M)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    return text.strip()


def crisis_answer(lang: str) -> Answer:
    lines = {"en": "You matter, and you do not have to go through this alone. Please talk to someone right now:",
             "hi": "आप मायने रखती हैं, और आपको यह अकेले नहीं झेलना है। कृपया अभी किसी से बात करें:",
             "ur": "آپ اہم ہیں، اور آپ کو یہ اکیلے نہیں جھیلنا۔ براہِ کرم ابھی کسی سے بات کریں:"}[lang if lang in ("hi", "ur") else "en"]
    nums = [content.helpline(h) for h in ("14416", "112", "1098")]
    body = "\n".join(f"{h['number']}: {content.tr(h['name'], lang)}" for h in nums if h)
    return Answer(text=f"{lines}\n{body}", provider="rules", crisis=True)


def _ask(system: str, user: str, accept, max_tokens: int = 700, allow_cloud=None) -> llm.TextResult | None:
    """allow_cloud=False means: no AI at all this time (the visitor's limit is used up); use the built-in answer."""
    if allow_cloud is False:
        return None
    res = llm.complete(system, user, accept, max_tokens=max_tokens, allow_cloud=allow_cloud)
    return res if res and res.text else None


# ------------------------------------------------------------------ rights explainer
KEYWORDS = {
    "dv": ["husband", "beat", "hit", "domestic", "in-laws", "sasural", "मारता", "पति", "घरेलू", "شوہر", "مارتا", "گھریلو"],
    "dowry": ["dowry", "dahej", "दहेज", "جہیز", "498a", "cruelty", "क्रूरता"],
    "posh": ["office", "boss", "colleague", "workplace", "posh", "manager", "दफ़्तर", "बॉस", "दफ्तर", "دفتر", "باس"],
    "police": ["fir", "police", "complaint", "पुलिस", "शिकायत", "پولیس", "شکایت", "thana", "थाना"],
    "sexual": ["stalk", "follow", "touch", "harass", "eve teasing", "पीछा", "छेड़", "پیچھا", "چھیڑ"],
    "maternity": ["maternity", "pregnan", "leave", "creche", "baby", "मातृत्व", "गर्भ", "زچگی", "حمل"],
    "equal_pay": ["salary", "pay", "wage", "night shift", "वेतन", "तनख़्वाह", "تنخواہ", "اجرت"],
    "property": ["property", "inherit", "land", "will", "stridhan", "संपत्ति", "ज़मीन", "विरासत", "جائیداد", "وراثت", "زمین"],
    "marriage": ["marriage", "divorce", "maintenance", "talaq", "alimony", "शादी", "तलाक़", "भरण", "شادی", "طلاق", "نان نفقہ"],
    "cyber": ["photo", "video", "morph", "deepfake", "online", "instagram", "whatsapp", "blackmail", "फ़ोटो", "तस्वीर",
              "ब्लैकमेल", "تصویر", "بلیک میل"],
    "girls": ["school", "minor", "child marriage", "pocso", "teacher", "स्कूल", "बाल विवाह", "اسکول", "کم عمری"],
    "seniors": ["old age", "pension", "son", "daughter-in-law", "elder", "senior", "बुज़ुर्ग", "पेंशन", "بزرگ", "پنشن"],
    "legal_aid": ["lawyer", "advocate", "legal aid", "court", "वकील", "कोर्ट", "وکیل", "عدالت"],
}


def match_guides(question: str, band: str | None = None, limit: int = 3) -> list[str]:
    q = (question or "").lower()
    allowed = {r["id"] for r in content.rights_for(band)}
    hits = [(sum(q.count(w) for w in words), gid) for gid, words in KEYWORDS.items() if gid in allowed]
    hits = [h for h in hits if h[0] > 0]
    hits.sort(reverse=True)
    out = [g for _, g in hits[:limit]]
    if band == "13-17" and "girls" in allowed:
        out = ["girls", *[g for g in out if g != "girls"]][:limit]
    return out or (["legal_aid"] if "legal_aid" in allowed else [])


def rights_answer(question: str, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    question = services.clean(question, 1200)
    if services.crisis(question):
        return crisis_answer(lang)
    guides = match_guides(question, band)
    facts = "\n\n".join(_guide_text(content.right(g), "en") for g in guides)
    system = _base(lang, band) + (" Explain the person's rights in plain words, then the practical next steps, then the "
                                  "helpline numbers that fit. Use the reference notes when they apply.")
    res = _ask(system, f"Question: {question}\n\nReference notes (checked):\n{facts}", _accept(), allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, guides=guides, notes=res.notes)
    return Answer(text="\n\n".join(_guide_text(content.right(g), lang) for g in guides), guides=guides)


def _guide_text(g: dict | None, lang: str) -> str:
    if not g:
        return ""
    tr = content.tr
    steps = "\n".join(f"{i}. {tr(s, lang)}" for i, s in enumerate(g["steps"], 1))
    nums = ", ".join(content.helpline(h)["number"] for h in g["helplines"] if content.helpline(h))
    return f"{tr(g['title'], lang)} ({tr(g['law'], lang)})\n{tr(g['summary'], lang)}\n{steps}\n{nums}"


# ------------------------------------------------------------------ letters and complaints
LETTERS = ("police", "posh", "dv", "maintenance", "rti", "pay", "cyber", "leave")
LETTER_TO = {
    "police": "The Station House Officer, {place} Police Station",
    "posh": "The Presiding Officer, Internal Committee, {org}",
    "dv": "The Protection Officer, {place}",
    "maintenance": "The Hon'ble Principal Judge, Family Court, {place}",
    "rti": "The Public Information Officer, {org}",
    "pay": "The Head of Human Resources, {org}",
    "cyber": "The Officer in Charge, Cyber Crime Cell, {place}",
    "leave": "The Head of Human Resources, {org}",
}
LETTER_SUBJECT = {
    "police": "Request to register an FIR",
    "posh": "Complaint of sexual harassment at the workplace under the POSH Act, 2013",
    "dv": "Request for help and a Domestic Incident Report under the Protection of Women from Domestic Violence Act, 2005",
    "maintenance": "Application for maintenance under Section 144 of the Bharatiya Nagarik Suraksha Sanhita, 2023",
    "rti": "Request for information under Section 6(1) of the Right to Information Act, 2005",
    "pay": "Request to review unequal pay under the Code on Wages, 2019",
    "cyber": "Complaint about online harassment and misuse of my images",
    "leave": "Notice of maternity leave under the Code on Social Security, 2020",
}
LETTER_ASK = {
    "police": "I request you to register an FIR on the above facts, give me a free copy, and take action under the law.",
    "posh": ("I request the Internal Committee to inquire into my complaint, keep my identity confidential, and grant "
             "interim relief during the inquiry if needed."),
    "dv": ("I request you to record a Domestic Incident Report, help me apply to the Magistrate for protection and other "
           "orders, and connect me with shelter, medical help and free legal aid as needed."),
    "maintenance": ("I pray that the Hon'ble Court grant me monthly maintenance, and interim maintenance while this "
                    "application is decided."),
    "rti": "Please provide the information above. I am ready to pay the prescribed fee.",
    "pay": "I request a written review of my pay and correction of any difference, with arrears, within 30 days.",
    "cyber": ("I request you to register my complaint, have the content removed from the platforms, and take action "
              "against the person responsible."),
    "leave": "Please confirm my leave in writing and the maternity benefit payable to me.",
}


def letter_template(kind: str, d: dict) -> str:
    g = lambda k, dflt="": (d.get(k) or "").strip() or dflt  # noqa: E731
    to = LETTER_TO[kind].format(place=g("place", "[place]"), org=g("org", "[organisation]"))
    who = g("name", "[Your name]")
    addr = g("address", "[Your address]")
    body = g("facts", "[What happened, with dates, places and names of the people involved]")
    when = g("when", "")
    dated = f"\nDate(s) of the incident(s): {when}" if when else ""
    return (f"To,\n{to}\n\nSubject: {LETTER_SUBJECT[kind]}\n\nRespected Sir/Madam,\n\n"
            f"I, {who}, residing at {addr}, submit the following:{dated}\n\n{body}\n\n{LETTER_ASK[kind]}\n\n"
            "Enclosed: copies of proof (messages, photos, medical papers, pay slips), if any.\n\n"
            f"Yours faithfully,\n{who}\n{g('phone', '[Phone, optional]')}\nDate: ____________\nPlace: {g('place', '__________')}")


def draft_letter(kind: str, details: dict, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    if kind not in LETTERS:
        raise services.Problem("err_not_allowed")
    if services.crisis(details.get("facts", "")):
        return crisis_answer(lang)
    base = letter_template(kind, details)
    system = _base(lang, band) + (" Rewrite this draft as a clear, formal, polite letter an Indian authority will accept. "
                                  "Keep every fact given, invent nothing, keep the placeholders in square brackets for "
                                  "anything missing, keep the legal references exactly. Output only the letter.")
    res = _ask(system, base, _accept(200), max_tokens=900, allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    return Answer(text=base)


# ------------------------------------------------------------------ resume and interviews
def resume(d: dict, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    g = lambda k: (d.get(k) or "").strip()  # noqa: E731
    lines = [g("name") or "[Your name]", " | ".join(x for x in (g("city"), g("email"), g("phone")) if x)]
    sections = [("SUMMARY", g("summary") or g("goal")), ("SKILLS", g("skills")), ("EXPERIENCE", g("work")),
                ("CAREER BREAK", g("break_note")), ("EDUCATION", g("education")), ("CERTIFICATES", g("certs")),
                ("LANGUAGES", g("languages"))]
    base = "\n".join(lines) + "\n\n" + "\n\n".join(f"{h}\n{t}" for h, t in sections if t)
    system = _base("en", band) + (" Improve this resume for the target job. Keep every fact; invent no employers, dates or "
                                  "degrees. Use strong action verbs and short bullet lines starting with '- '. If there is a "
                                  "career break, present it confidently. Then, after a line '---', give 3 short tips in "
                                  f"{LANG_NAME.get(lang, 'English')}.")
    res = _ask(system, f"Target job: {g('target') or 'any suitable job'}\n\n{base}", _accept(150), max_tokens=1000,
               allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    return Answer(text=base)


QUESTIONS = {
    "general": ["Tell me about yourself.", "Why do you want this job?", "What are your strengths?",
                "Tell me about a problem you solved.", "Where do you see yourself in three years?",
                "What salary do you expect?"],
    "restart": ["You have a gap in your career. Tell us about it.", "How have you kept your skills up to date?",
                "How will you manage work and family responsibilities?", "What did you learn during your break?"],
    "first": ["Tell me about a school or college project you are proud of.", "How do you handle a deadline?",
              "Tell me about a time you worked in a team.", "What do you want to learn in your first job?"],
}


def interview_questions(role: str, kind: str = "general", lang: str = "en", band: str | None = None, allow_cloud=None) -> list[str]:
    system = _base(lang, band) + " List 6 likely interview questions for this role, one per line, no numbering, nothing else."
    res = _ask(system, f"Role: {services.clean(role, 80) or 'entry-level job'}. Situation: {kind}.",
               lambda t: len([x for x in t.splitlines() if x.strip()]) >= 4, max_tokens=300, allow_cloud=allow_cloud)
    if res:
        qs = [re.sub(r"^[\s\-*•\d.)]+", "", x).strip() for x in res.text.splitlines()]
        qs = [q for q in qs if len(q) > 8][:8]
        if len(qs) >= 4:
            return qs
    return QUESTIONS.get(kind, QUESTIONS["general"])[:4] + QUESTIONS["general"][:2]


def interview_feedback(question: str, answer: str, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    answer = services.clean(answer, 2000)
    system = _base(lang, band) + (" You are a friendly interview coach. Give: one thing done well, two things to improve "
                                  "(use the STAR method: Situation, Task, Action, Result), and a stronger sample answer of "
                                  "about 80 words.")
    res = _ask(system, f"Question: {question}\nAnswer: {answer}", _accept(), allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    words = len(answer.split())
    tips = []
    tips.append("Good length." if 40 <= words <= 180 else ("Add more detail: aim for 1 to 2 minutes (about 80 to 150 words)."
                                                          if words < 40 else "Keep it shorter and focused: about 150 words."))
    if not re.search(r"\d", answer):
        tips.append("Add a number or result (for example 'served 40 customers a day' or 'cut errors by half').")
    if not re.search(r"\b(I|my|me)\b", answer, re.I):
        tips.append("Say what you did yourself: use 'I', not only 'we'.")
    tips.append("Use STAR: the Situation, your Task, the Action you took and the Result.")
    return Answer(text="\n".join(f"- {t}" for t in tips))


# ------------------------------------------------------------------ business
IDEAS = {
    "food": ["Home tiffin service for office workers or students", "Pickles, papad and spice mixes sold through WhatsApp",
             "Healthy millet snacks for schools and gyms"],
    "sewing": ["Blouse and alteration service from home", "School uniforms for local schools",
               "Cloth bags and reusable period pads for shops and NGOs"],
    "beauty": ["Home-visit mehendi and bridal makeup", "Herbal soaps and oils", "Training classes for beginners"],
    "teaching": ["Home tuition for nearby children", "Spoken English or computer classes", "Online tuition in your language"],
    "farming": ["Mushroom growing in a small room", "Kitchen-garden seedlings and organic manure", "Dairy products with an SHG"],
    "tech": ["Mobile and computer repair", "Social media pages for small shops", "Typing, forms and online services centre"],
    "crafts": ["Handmade jewellery sold online", "Festival decorations and rakhis", "Painted pots and home decor"],
}


def business_ideas(interests: str, budget: int = 0, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    system = _base(lang, band) + (" Suggest 5 practical small or home-based business ideas that fit the interests and budget. "
                                  "For each: one line on what it is, rough starting cost in rupees, and the first step. "
                                  "Mention Mudra loans or SHGs where they help.")
    res = _ask(system, f"Interests: {services.clean(interests, 300)}. Starting budget: ₹{budget or 'very small'}.", _accept(),
               allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    il = (interests or "").lower()
    keys = [k for k in IDEAS if k in il or (k == "sewing" and "tailor" in il) or (k == "teaching" and "teach" in il)]
    ideas = [i for k in (keys or ["food", "sewing", "tech"]) for i in IDEAS[k]][:5]
    return Answer(text="\n".join(f"{n}. {i}" for n, i in enumerate(ideas, 1)))


def business_plan(d: dict, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    g = lambda k: (str(d.get(k) or "")).strip()  # noqa: E731
    base = (f"Business: {g('idea')}\nPlace: {g('city')}\nCustomers: {g('customers')}\nStarting money: ₹{g('money') or '0'}\n"
            f"Price idea: {g('price')}\nSkills: {g('skills')}")
    system = _base(lang, band) + (" Write a one-page simple business plan with these parts: the idea; customers; what to "
                                  "buy to start and rough cost; price and profit per item; how to find customers (WhatsApp, "
                                  "local shops, GeM); money (own savings, SHG, Mudra Shishu up to ₹50,000); registration "
                                  "(free Udyam, FSSAI basic registration for food); first 30 days. Keep it short.")
    res = _ask(system, base, _accept(200), max_tokens=1100, allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    plan = ["1. The idea: " + (g("idea") or "[your idea]"), "2. Customers: " + (g("customers") or "[who will buy]"),
            "3. Start-up list and cost: list everything you need to buy, with prices.",
            "4. Price and profit: price per item minus cost of making it = profit per item.",
            "5. Finding customers: WhatsApp status and groups, local shops, word of mouth.",
            "6. Money: own savings, your SHG, or a Mudra Shishu loan (up to ₹50,000, no security).",
            "7. Registration: free Udyam registration; FSSAI basic registration if you sell food.",
            "8. First 30 days: make samples, get 10 first customers, ask for feedback, keep a daily notebook of money in and out."]
    return Answer(text="\n".join(plan))


# ------------------------------------------------------------------ pay negotiation practice
def negotiate(role: str, offer: int, target: int, history: list[dict], lang: str = "en", band: str | None = None,
              allow_cloud=None) -> Answer:
    """The AI plays a fair but firm HR manager; after each reply it adds one coaching tip."""
    last = history[-1]["text"] if history else ""
    if services.crisis(last):
        return crisis_answer(lang)
    convo = "\n".join(f"{'Candidate' if h['who'] == 'me' else 'HR'}: {h['text']}" for h in history[-8:])
    system = _base(lang, band) + (f" Role-play an HR manager in India hiring for '{role}'. The offer is ₹{offer} a month. "
                                  "Be realistic: push back once or twice, then agree to something fair if the candidate "
                                  "gives good reasons. Reply as HR in 2-4 sentences. Then on a new line starting 'Tip:' "
                                  "give the candidate one short coaching tip.")
    res = _ask(system, convo or "Candidate: Hello, thank you for the offer.", _accept(30), max_tokens=350,
               allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    step = len([h for h in history if h["who"] == "me"])
    lines = [f"Thank you. The offer for {role or 'this role'} is ₹{offer:,} a month. What do you have in mind?",
             "That is above our budget for this level. Can you tell me why you are asking for more?",
             f"I understand. I can check whether we can go to ₹{int(offer + (target - offer) * 0.6):,}, with a review after "
             "six months. Would that work for you?",
             "Let me confirm this with the team and send the revised offer in writing."]
    tips = ["Tip: Thank them, then name a specific figure based on market pay, not on what you need.",
            "Tip: Give two reasons: your skills and results, and the market rate for the role.",
            "Tip: If the salary cannot move, ask about joining bonus, flexible hours, training or an earlier review.",
            "Tip: Always ask for the final offer in writing."]
    i = min(step, len(lines) - 1)
    return Answer(text=f"{lines[i]}\n{tips[i]}")


# ------------------------------------------------------------------ AI mentor (from old EmpowHer)
def mentor_chat(question: str, lang: str = "en", band: str | None = None, allow_cloud=None) -> Answer:
    question = services.clean(question, 1200)
    if services.crisis(question):
        return crisis_answer(lang)
    system = _base(lang, band) + (" Act as a wise, encouraging mentor on studies, career, money, confidence and life choices. "
                                  "Give practical next steps and free Indian resources where they fit. Keep it under 200 words.")
    res = _ask(system, question, _accept(), allow_cloud=allow_cloud)
    if res:
        return Answer(text=_clean(res.text), provider=res.provider, notes=res.notes)
    return Answer(text={"en": "The AI mentor is busy right now. Meanwhile, a verified human mentor can help: see the mentors "
                              "list on this page.",
                        "hi": "एआई मेंटर अभी व्यस्त है। तब तक, एक सत्यापित मेंटर मदद कर सकती हैं: इसी पेज पर मेंटरों की सूची देखें।",
                        "ur": "اے آئی مینٹر ابھی مصروف ہے۔ تب تک، ایک تصدیق شدہ مینٹر مدد کر سکتی ہیں: اسی صفحے پر مینٹرز کی فہرست دیکھیں۔"
                        }.get(lang, "The AI mentor is busy right now."))
