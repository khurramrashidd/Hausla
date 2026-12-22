import streamlit as st

from hausla import ai, services, ui

t, L = ui.t, ui.L
band = ui.band()
teen = band == "13-17"
db = ui.db()

FIELDS = {"tech": L("Technology", "टेक्नोलॉजी", "ٹیکنالوجی"), "business": L("Business", "व्यवसाय", "کاروبار"),
          "finance": L("Money and banking", "पैसा और बैंकिंग", "پیسہ اور بینکاری"), "health": L("Health", "स्वास्थ्य", "صحت"),
          "education": L("Teaching and studies", "पढ़ाई और शिक्षण", "تعلیم اور تدریس"), "law": L("Law", "क़ानून", "قانون"),
          "government": L("Government jobs", "सरकारी नौकरी", "سرکاری نوکری"), "arts": L("Arts and media", "कला और मीडिया", "فنون اور میڈیا"),
          "science": L("Science", "विज्ञान", "سائنس"), "skills": L("Trades and skills", "हुनर और कारीगरी", "ہنر اور کاریگری")}
FIELDS.update({f: f.title() for f in services.FIELDS if f not in FIELDS})
STATUS = {"pending": L("Waiting", "प्रतीक्षा में", "منتظر"), "active": L("Active", "चालू", "جاری"),
          "declined": L("Declined", "अस्वीकार", "نامنظور"), "ended": L("Ended", "समाप्त", "ختم")}

ui.hero(t("nav_mentors"),
        L("Women who have been there, checked by Hausla, giving their time free. Ask about studies, jobs, a business, money or "
          "confidence. Or ask the AI mentor any time.",
          "वे महिलाएँ जो इस राह से गुज़री हैं, हौसला से जाँची हुई, मुफ़्त समय देती हैं। पढ़ाई, नौकरी, व्यवसाय, पैसे या आत्मविश्वास के बारे में "
          "पूछें। या कभी भी एआई मेंटर से पूछें।",
          "وہ خواتین جو اس راہ سے گزری ہیں، حوصلہ سے جانچی ہوئی، مفت وقت دیتی ہیں۔ پڑھائی، نوکری، کاروبار، پیسے یا اعتماد کے بارے میں "
          "پوچھیں۔ یا کبھی بھی اے آئی مینٹر سے پوچھیں۔"))

names = [L("Find a mentor", "मेंटर खोजें", "مینٹر تلاش کریں"), L("My mentorships", "मेरी मेंटरशिप", "میری مینٹرشپ"),
         L("AI mentor", "एआई मेंटर", "اے آئی مینٹر")]
if not teen:
    names.append(L("Become a mentor", "मेंटर बनें", "مینٹر بنیں"))
tabs = st.tabs(names)

with tabs[0]:
    if teen:
        ui.note(L("You will only see mentors who agreed to mentor teens. A parent or guardian must agree before you ask. Never share "
                  "your phone number, address, school name or photos, and tell an adult if anything feels wrong.",
                  "आपको सिर्फ़ वे मेंटर दिखेंगी जिन्होंने किशोरों को मेंटर करने की हामी दी है। पूछने से पहले माता-पिता या अभिभावक की सहमति ज़रूरी है। "
                  "कभी अपना फ़ोन नंबर, पता, स्कूल का नाम या तस्वीरें साझा न करें, और कुछ भी ग़लत लगे तो किसी बड़े को बताएँ।",
                  "آپ کو صرف وہ مینٹرز نظر آئیں گی جنہوں نے نوعمروں کو مینٹر کرنے کی حامی بھری ہے۔ پوچھنے سے پہلے والدین یا سرپرست کی رضامندی ضروری ہے۔ "
                  "کبھی اپنا فون نمبر، پتہ، اسکول کا نام یا تصاویر شیئر نہ کریں، اور کچھ بھی غلط لگے تو کسی بڑے کو بتائیں۔"))
    field = st.selectbox(L("Area", "क्षेत्र", "شعبہ"), [""] + list(services.FIELDS), format_func=lambda f: FIELDS.get(f) or t("all"))
    rows = services.mentors(db, field or None, for_minor=teen)
    if not rows:
        st.info(L("No mentors here yet. Try another area, or ask the AI mentor.", "यहाँ अभी कोई मेंटर नहीं है। दूसरा क्षेत्र देखें, या एआई मेंटर से पूछें।",
                  "یہاں ابھی کوئی مینٹر نہیں۔ دوسرا شعبہ دیکھیں، یا اے آئی مینٹر سے پوچھیں۔"))
    p = ui.me() if ui.signed_in() else None
    for m in rows:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(m['name'])}** " + ui.pill(FIELDS.get(m["field"], m["field"])) +
                        (ui.pill(L("Mentors teens", "किशोरों की मेंटर", "نوعمروں کی مینٹر"), "open") if m.get("teens") else ""),
                        unsafe_allow_html=True)
            st.caption(" · ".join(x for x in (m.get("role"), m.get("city"),
                                               L(f"{m['years']} years' experience", f"{m['years']} साल का अनुभव", f"{m['years']} سال کا تجربہ")
                                               if m.get("years") else "", m.get("langs")) if x))
            st.write(m["about"])
            if p and m["uid"] != ui.uid():
                with st.popover(L("Ask for mentoring", "मेंटरशिप माँगें", "مینٹرشپ مانگیں"), icon=":material/handshake:"):
                    goal = st.text_area(L("What would you like help with?", "आपको किस बात में मदद चाहिए?", "آپ کو کس بات میں مدد چاہیے؟"),
                                        key=f"goal_{m['id']}", max_chars=600)
                    ok = st.checkbox(L("My parent or guardian knows and agrees", "मेरे माता-पिता या अभिभावक जानते हैं और सहमत हैं",
                                       "میرے والدین یا سرپرست جانتے ہیں اور راضی ہیں"), key=f"gd_{m['id']}") if teen else True
                    if st.button(L("Send request", "अनुरोध भेजें", "درخواست بھیجیں"), key=f"req_{m['id']}", type="primary") and ui.use_post():
                        try:
                            services.request_mentor(db, ui.uid(), p, m["id"], goal, guardian_ok=bool(ok))
                            st.success(L("Sent. You will see her answer under My mentorships.", "भेज दिया। उनका जवाब 'मेरी मेंटरशिप' में दिखेगा।",
                                         "بھیج دیا۔ ان کا جواب 'میری مینٹرشپ' میں نظر آئے گا۔"))
                        except services.Problem as exc:
                            ui.problem(exc)
            ui.report_button("mentors", m["id"], key=f"m_{m['id']}")
    if not ui.signed_in():
        ui.need_profile(L("Sign in to ask a mentor.", "मेंटर से पूछने के लिए साइन इन करें।", "مینٹر سے پوچھنے کے لیے سائن ان کریں۔"))

with tabs[1]:
    p = ui.need_profile()
    if p:
        mine = services.my_mentorships(db, ui.uid())
        if not mine:
            st.info(L("No mentorships yet.", "अभी कोई मेंटरशिप नहीं।", "ابھی کوئی مینٹرشپ نہیں۔"))
        for r in mine:
            i_am_mentor = r["mentor"] == ui.uid()
            other = r["mentee_name"] if i_am_mentor else r["mentor_name"]
            role = L("You mentor", "आप मेंटर हैं", "آپ مینٹر ہیں") if i_am_mentor else L("Your mentor", "आपकी मेंटर", "آپ کی مینٹر")
            with st.expander(f"{other} · {role} · {STATUS.get(r['status'], r['status'])}", expanded=r["status"] == "active"):
                st.caption(L("Goal", "लक्ष्य", "مقصد") + f": {r['goal']}")
                if r.get("minor"):
                    st.caption(L("This mentee is under 18: keep all talk here, and do not share or ask for contact details.",
                                 "यह मेंटी 18 से कम है: सारी बातचीत यहीं रखें, और संपर्क जानकारी न दें न माँगें।",
                                 "یہ مینٹی 18 سے کم ہے: ساری بات چیت یہیں رکھیں، اور رابطے کی تفصیل نہ دیں نہ مانگیں۔"))
                if r["status"] == "pending" and i_am_mentor:
                    c1, c2 = st.columns(2)
                    if c1.button(L("Accept", "स्वीकार", "قبول"), key=f"acc_{r['id']}", type="primary"):
                        services.answer_request(db, ui.uid(), r["id"], True)
                        st.rerun()
                    if c2.button(L("Decline", "अस्वीकार", "نامنظور"), key=f"dec_{r['id']}"):
                        services.answer_request(db, ui.uid(), r["id"], False)
                        st.rerun()
                if r["status"] in ("active", "ended"):
                    for msg in services.messages(db, ui.uid(), r["id"]):
                        me_ = msg["from"] == ui.uid()
                        st.markdown(f'<div class="hs-msg {"me" if me_ else ""}" dir="auto"><div class="who">{ui.esc(msg["name"])} · '
                                    f'{ui.esc(msg.get("created", "")[:16].replace("T", " "))}</div>{ui.esc(msg["text"])}</div>',
                                    unsafe_allow_html=True)
                        if not me_:
                            ui.report_button("messages", msg["id"], key=f"msg_{msg['id']}")
                if r["status"] == "active":
                    with st.form(f"send_{r['id']}", clear_on_submit=True, border=False):
                        text = st.text_area(L("Message", "संदेश", "پیغام"), max_chars=1200, height=80, key=f"txt_{r['id']}")
                        c1, c2 = st.columns([3, 1])
                        send = c1.form_submit_button(L("Send", "भेजें", "بھیجیں"), type="primary", icon=":material/send:")
                        end = c2.form_submit_button(L("End", "समाप्त", "ختم"))
                    if send and ui.use_post():
                        try:
                            services.send_message(db, ui.uid(), p, r["id"], text)
                            st.rerun()
                        except services.Problem as exc:
                            ui.problem(exc)
                    if end:
                        services.end_mentorship(db, ui.uid(), r["id"])
                        st.rerun()

with tabs[2]:
    hist = st.session_state.setdefault("am_hist", [])
    for h in hist:
        with st.chat_message("user" if h["who"] == "me" else "assistant"):
            st.markdown(h["text"])
    q = st.chat_input(L("Ask the AI mentor", "एआई मेंटर से पूछें", "اے آئی مینٹر سے پوچھیں"), key="am_in", max_chars=1200)
    if q:
        hist.append({"who": "me", "text": services.clean(q, 1200)})
        with st.spinner(t("thinking")):
            ans = ai.mentor_chat(q, ui.lang(), band, allow_cloud=ui.ai_gate())
        if ans.crisis:
            ui.show_answer(ans, key="am")
        else:
            hist.append({"who": "ai", "text": ans.text})
            st.rerun()
    st.caption(t("not_saved"))

if not teen:
    with tabs[3]:
        p = ui.need_profile(L("Sign in to become a mentor.", "मेंटर बनने के लिए साइन इन करें।", "مینٹر بننے کے لیے سائن ان کریں۔"))
        if p:
            old = db.get("mentors", ui.uid())
            if old:
                st.info(L("Your mentor profile status", "आपकी मेंटर प्रोफ़ाइल की स्थिति", "آپ کی مینٹر پروفائل کی حالت") + ": " +
                        {"pending": L("waiting for checks", "जाँच की प्रतीक्षा", "جانچ کا انتظار"), "approved": L("live", "दिख रही है", "نظر آ رہی ہے"),
                         "rejected": L("not approved", "स्वीकृत नहीं", "منظور نہیں")}.get(old["status"], old["status"]))
            st.markdown(L("Hausla checks every mentor before she appears: we look at the LinkedIn or work profile you give.",
                          "हर मेंटर के दिखने से पहले हौसला जाँच करता है: हम आपकी दी गई लिंक्डइन या काम की प्रोफ़ाइल देखते हैं।",
                          "ہر مینٹر کے نظر آنے سے پہلے حوصلہ جانچ کرتا ہے: ہم آپ کی دی ہوئی لنکڈ اِن یا کام کی پروفائل دیکھتے ہیں۔"))
            with st.form("mentor_apply"):
                o = old or {}
                c1, c2 = st.columns(2)
                fld = c1.selectbox(L("Area", "क्षेत्र", "شعبہ"), list(services.FIELDS), format_func=FIELDS.get,
                                   index=list(services.FIELDS).index(o["field"]) if o.get("field") in services.FIELDS else 0)
                role = c2.text_input(L("Your role", "आपका पद", "آپ کا عہدہ"), value=o.get("role", ""), max_chars=80)
                years = c1.number_input(L("Years of experience", "अनुभव के साल", "تجربے کے سال"), 0, 60, int(o.get("years", 3)))
                langs = c2.text_input(L("Languages you speak", "आप कौन सी भाषाएँ बोलती हैं", "آپ کون سی زبانیں بولتی ہیں"), value=o.get("langs", ""),
                                      max_chars=60)
                about = st.text_area(L("How you can help (at least 40 characters, no phone or email)",
                                       "आप कैसे मदद कर सकती हैं (कम से कम 40 अक्षर, फ़ोन या ईमेल नहीं)",
                                       "آپ کیسے مدد کر سکتی ہیں (کم از کم 40 حروف، فون یا ای میل نہیں)"), value=o.get("about", ""), max_chars=800)
                link = st.text_input(L("LinkedIn or work profile (https://...)", "लिंक्डइन या काम की प्रोफ़ाइल (https://...)",
                                       "لنکڈ اِن یا کام کی پروفائل (https://...)"), value=o.get("link", ""), max_chars=200)
                teens_ = st.checkbox(L("I am happy to mentor girls aged 13 to 17 (all talk stays on Hausla, no contact details)",
                                       "मैं 13 से 17 साल की लड़कियों को मेंटर करने को तैयार हूँ (सारी बात हौसला पर, कोई संपर्क जानकारी नहीं)",
                                       "میں 13 سے 17 سال کی لڑکیوں کو مینٹر کرنے کو تیار ہوں (ساری بات حوصلہ پر، کوئی رابطہ تفصیل نہیں)"),
                                     value=bool(o.get("teens")))
                go = st.form_submit_button(t("send_review"), type="primary")
            if go and ui.use_post():
                try:
                    services.apply_mentor(db, ui.uid(), p, {"field": fld, "role": role, "years": years, "langs": langs, "about": about,
                                                            "link": link, "teens": teens_})
                    st.success(t("sent_for_review"))
                except services.Problem as exc:
                    ui.problem(exc)
