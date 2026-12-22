from datetime import date, timedelta

import streamlit as st

from hausla import ai, content, pdf, services, tools, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
teen = band == "13-17"
g = content.guides()

ui.hero(t("nav_work"),
        L("Free skill courses, a fresh start after a break, maternity leave, a better resume, interview practice and fair pay.",
          "मुफ़्त कौशल कोर्स, ब्रेक के बाद नई शुरुआत, मातृत्व अवकाश, बेहतर रेज़्यूमे, इंटरव्यू अभ्यास और बराबर वेतन।",
          "مفت ہنر کورس، وقفے کے بعد نئی شروعات، زچگی کی چھٹی، بہتر ریزیومے، انٹرویو کی مشق اور برابر تنخواہ۔"))

names = [L("Skills and jobs", "कौशल और नौकरी", "ہنر اور نوکری"), L("Resume coach", "रेज़्यूमे कोच", "ریزیومے کوچ"),
         L("Interview practice", "इंटरव्यू अभ्यास", "انٹرویو کی مشق"), L("Fair pay", "बराबर वेतन", "برابر تنخواہ")]
if not teen:
    names += [L("Career restart", "करियर की नई शुरुआत", "کیریئر کی نئی شروعات"), L("Maternity leave", "मातृत्व अवकाश", "زچگی کی چھٹی")]
tabs = st.tabs(names)

# ------------------------------------------------------------------ skills
with tabs[0]:
    st.markdown(L("Free, trusted places to learn and find work:", "सीखने और काम खोजने की मुफ़्त, भरोसेमंद जगहें:",
                  "سیکھنے اور کام تلاش کرنے کی مفت، قابلِ اعتماد جگہیں:"))
    cols = st.columns(2)
    for i, p in enumerate(g["platforms"]):
        with cols[i % 2], st.container(border=True):
            st.markdown(f"**[{p['name']}]({p['url']})**")
            st.caption(tr(p["what"]))
    ui.note(L("A real job never asks you to pay a fee to join. Check the company, and never send money or documents to a "
              "'recruiter' on WhatsApp alone.",
              "असली नौकरी में जुड़ने के लिए कभी फ़ीस नहीं माँगी जाती। कंपनी की जाँच करें, और सिर्फ़ व्हाट्सऐप वाले 'रिक्रूटर' को कभी पैसे या दस्तावेज़ न भेजें।",
              "اصلی نوکری میں شامل ہونے کے لیے کبھی فیس نہیں مانگی جاتی۔ کمپنی کی جانچ کریں، اور صرف واٹس ایپ والے 'ریکروٹر' کو کبھی پیسے یا دستاویزات نہ بھیجیں۔"))

# ------------------------------------------------------------------ resume
with tabs[1]:
    with st.form("resume"):
        c1, c2 = st.columns(2)
        d = {"name": c1.text_input(L("Name", "नाम", "نام"), max_chars=60),
             "target": c2.text_input(L("Job you want", "जो नौकरी चाहिए", "جو نوکری چاہیے"), max_chars=80),
             "city": c1.text_input(L("City", "शहर", "شہر"), max_chars=40),
             "email": c2.text_input(L("Email (only printed on the resume)", "ईमेल (सिर्फ़ रेज़्यूमे पर छपेगा)", "ای میل (صرف ریزیومے پر چھپے گا)"),
                                    max_chars=80),
             "summary": st.text_area(L("About you in 2 lines", "2 पंक्तियों में आपके बारे में", "2 سطروں میں آپ کے بارے میں"), max_chars=400,
                                     height=70),
             "skills": st.text_input(L("Skills (comma separated)", "कौशल (कॉमा से अलग)", "ہنر (کوما سے الگ)"), max_chars=300),
             "work": st.text_area(L("Work or projects (one per line)", "काम या प्रोजेक्ट (हर पंक्ति में एक)", "کام یا پروجیکٹ (ہر سطر میں ایک)"),
                                  max_chars=1500, height=110),
             "education": st.text_area(L("Education", "शिक्षा", "تعلیم"), max_chars=600, height=70),
             "certs": st.text_input(L("Certificates", "प्रमाणपत्र", "سرٹیفکیٹ"), max_chars=300),
             "languages": st.text_input(L("Languages", "भाषाएँ", "زبانیں"), max_chars=100)}
        if not teen:
            d["break_note"] = st.text_input(L("Career break, if any (dates and what you did)", "करियर ब्रेक, अगर है (तारीख़ें और क्या किया)",
                                              "کیریئر بریک، اگر ہے (تاریخیں اور کیا کیا)"), max_chars=200)
        go = st.form_submit_button(L("Make my resume", "मेरा रेज़्यूमे बनाएँ", "میرا ریزیومے بنائیں"), type="primary",
                                   icon=":material/description:")
    if go:
        with st.spinner(t("thinking")):
            st.session_state.resume_ans = ai.resume(d, ui.lang(), band, allow_cloud=ui.ai_gate())
    ans = st.session_state.get("resume_ans")
    if ans and ans.text:
        text = st.text_area(L("Your resume (edit freely)", "आपका रेज़्यूमे (जितना चाहें बदलें)", "آپ کا ریزیومے (جتنا چاہیں بدلیں)"),
                            ans.text.split("\n---")[0], height=380, key="resume_text")
        ui.ai_note(ans)
        if "\n---" in ans.text:
            st.markdown(f"**{L('Tips', 'सुझाव', 'تجاویز')}**")
            st.markdown(ans.text.split("\n---", 1)[1])
        st.download_button(L("Download PDF", "PDF डाउनलोड करें", "PDF ڈاؤن لوڈ کریں"), pdf.document("Resume", text, "resume"),
                           file_name="hausla-resume.pdf", mime="application/pdf", icon=":material/picture_as_pdf:")

# ------------------------------------------------------------------ interview
with tabs[2]:
    kinds = {"general": L("Any job", "कोई भी नौकरी", "کوئی بھی نوکری"), "first": L("My first job", "मेरी पहली नौकरी", "میری پہلی نوکری")}
    if not teen:
        kinds["restart"] = L("Coming back after a break", "ब्रेक के बाद वापसी", "وقفے کے بعد واپسی")
    c1, c2 = st.columns(2)
    role = c1.text_input(L("Role", "पद", "عہدہ"), key="iv_role", max_chars=80)
    kind = c2.selectbox(L("Situation", "स्थिति", "صورتحال"), list(kinds), format_func=kinds.get, key="iv_kind")
    if st.button(L("Give me questions", "मुझे सवाल दें", "مجھے سوال دیں"), icon=":material/quiz:"):
        with st.spinner(t("thinking")):
            st.session_state.iv_qs = ai.interview_questions(role, kind, ui.lang(), band, allow_cloud=ui.ai_gate())
    qs = st.session_state.get("iv_qs") or ai.QUESTIONS[kind][:4] + ai.QUESTIONS["general"][:2]
    q = st.selectbox(L("Practise this question", "यह सवाल अभ्यास करें", "اس سوال کی مشق کریں"), qs, key="iv_q")
    ui.read_aloud(q, key="ra_iv_q")
    with st.form("iv_answer"):
        a = st.text_area(L("Your answer", "आपका जवाब", "آپ کا جواب"), height=140, max_chars=2000)
        fb = st.form_submit_button(L("Get feedback", "प्रतिक्रिया पाएँ", "رائے حاصل کریں"), type="primary")
    if fb and a.strip():
        with st.spinner(t("thinking")):
            ans = ai.interview_feedback(q, a, ui.lang(), band, allow_cloud=ui.ai_gate())
        ui.show_answer(ans, key="iv")

# ------------------------------------------------------------------ fair pay
with tabs[3]:
    kinds = {"regular": L("Salaried job (per month)", "वेतन वाली नौकरी (प्रति माह)", "تنخواہ والی نوکری (ماہانہ)"),
             "self": L("Self-employed (per month)", "स्वरोज़गार (प्रति माह)", "خود روزگار (ماہانہ)"),
             "casual": L("Daily wage (per day)", "दिहाड़ी (प्रति दिन)", "دیہاڑی (یومیہ)")}
    c1, c2 = st.columns(2)
    k = c1.selectbox(L("Type of work", "काम का प्रकार", "کام کی قسم"), list(kinds), format_func=kinds.get)
    pay = c2.number_input(L("Your pay in ₹ (optional)", "आपका वेतन ₹ में (वैकल्पिक)", "آپ کی تنخواہ ₹ میں (اختیاری)"), min_value=0, step=500)
    r = tools.wage_gap(k, pay or None)
    top = max(r.men, r.women, r.yours or 0)
    bars = [(L("Men (average)", "पुरुष (औसत)", "مرد (اوسط)"), r.men, "#0F4784"),
            (L("Women (average)", "महिलाएँ (औसत)", "خواتین (اوسط)"), r.women, "#C2185B")]
    if r.yours:
        bars.append((L("You", "आप", "آپ"), int(r.yours), "#F2A93B"))
    st.markdown("".join(f'<div class="hs-bar"><span>{ui.esc(n)}</span><div class="track"><span style="width:{v / top * 100:.1f}%;'
                        f'background:{c}"></span></div><span class="v">{ui.rupees(v)}</span></div>' for n, v, c in bars),
                unsafe_allow_html=True)
    st.markdown(L(f"Nationally, women earn **{r.national_gap}% less** than men in this kind of work.",
                  f"देश भर में, इस तरह के काम में महिलाएँ पुरुषों से **{r.national_gap}% कम** कमाती हैं।",
                  f"ملک بھر میں، اس قسم کے کام میں خواتین مردوں سے **{r.national_gap}% کم** کماتی ہیں۔"))
    if r.vs_men:
        st.markdown(L(f"Your pay is **{r.vs_men}%** of the average man's.", f"आपका वेतन औसत पुरुष के वेतन का **{r.vs_men}%** है।",
                      f"آپ کی تنخواہ اوسط مرد کی تنخواہ کا **{r.vs_men}%** ہے۔"))
    st.caption(L("Source", "स्रोत", "ماخذ") + f": {tools.PLFS_SOURCE}. " +
               L("Equal pay for the same work is your right under the Code on Wages, 2019.",
                 "समान काम के लिए समान वेतन वेतन संहिता, 2019 के तहत आपका अधिकार है।",
                 "یکساں کام کے لیے یکساں تنخواہ ویج کوڈ، 2019 کے تحت آپ کا حق ہے۔"))

    if not teen:
        st.markdown(f"#### {L('Practise asking for more', 'ज़्यादा माँगने का अभ्यास करें', 'زیادہ مانگنے کی مشق کریں')}")
        st.caption(L("The AI plays an HR manager. Practise here, then ask for real.", "एआई HR मैनेजर बनता है। यहाँ अभ्यास करें, फिर असल में माँगें।",
                     "اے آئی HR مینیجر بنتا ہے۔ یہاں مشق کریں، پھر اصل میں مانگیں۔"))
        c1, c2, c3 = st.columns(3)
        n_role = c1.text_input(L("Role", "पद", "عہدہ"), key="ng_role", max_chars=80)
        offer = c2.number_input(L("Offer ₹/month", "प्रस्ताव ₹/माह", "پیشکش ₹/ماہ"), min_value=0, value=20000, step=1000, key="ng_offer")
        target = c3.number_input(L("You want ₹/month", "आप चाहती हैं ₹/माह", "آپ چاہتی ہیں ₹/ماہ"), min_value=0, value=25000, step=1000,
                                 key="ng_target")
        hist = st.session_state.setdefault("ng_hist", [])
        for h in hist:
            st.markdown(f'<div class="hs-msg {"me" if h["who"] == "me" else ""}" dir="auto"><div class="who">'
                        f'{ui.esc(L("You", "आप", "آپ") if h["who"] == "me" else "HR")}</div>{ui.esc(h["text"])}</div>',
                        unsafe_allow_html=True)
        said = st.chat_input(L("Say something to HR", "HR से कुछ कहें", "HR سے کچھ کہیں"), key="ng_in", max_chars=600)
        if said:
            hist.append({"who": "me", "text": services.clean(said, 600)})
            with st.spinner(t("thinking")):
                ans = ai.negotiate(n_role, int(offer), int(target), hist, ui.lang(), band, allow_cloud=ui.ai_gate())
            if ans.crisis:
                ui.show_answer(ans, key="ng")
            else:
                hist.append({"who": "hr", "text": ans.text})
                st.rerun()
        if hist and st.button(L("Start again", "फिर से शुरू करें", "دوبارہ شروع کریں"), key="ng_reset"):
            st.session_state.ng_hist = []
            st.rerun()

if not teen:
    # -------------------------------------------------------------- restart
    with tabs[4]:
        ui.steps(g["restart"])
        st.page_link(ui.PAGES["mentors"], label=L("Find a mentor who restarted too", "ऐसी मेंटर खोजें जिन्होंने भी फिर शुरुआत की",
                                                  "ایسی مینٹر تلاش کریں جنہوں نے بھی دوبارہ شروعات کی"), icon=":material/diversity_3:")

    # -------------------------------------------------------------- maternity
    with tabs[5]:
        st.markdown(L("Under the Code on Social Security, 2020: 26 weeks of paid leave (up to 8 before the due date) if you worked at "
                      "least 80 days for the employer in the last 12 months; 12 weeks for adoption of a baby under 3 months or for "
                      "a commissioning mother.",
                      "सामाजिक सुरक्षा संहिता, 2020 के तहत: 26 हफ़्ते की सवेतन छुट्टी (नियत तारीख़ से 8 हफ़्ते पहले तक), अगर आपने पिछले 12 महीनों में "
                      "नियोक्ता के लिए कम से कम 80 दिन काम किया है; 3 महीने से छोटे बच्चे को गोद लेने या कमीशनिंग माँ के लिए 12 हफ़्ते।",
                      "سوشل سیکیورٹی کوڈ، 2020 کے تحت: 26 ہفتے کی تنخواہ والی چھٹی (مقررہ تاریخ سے 8 ہفتے پہلے تک)، اگر آپ نے پچھلے 12 مہینوں میں "
                      "آجر کے لیے کم از کم 80 دن کام کیا ہے؛ 3 ماہ سے چھوٹے بچے کو گود لینے یا کمیشننگ ماں کے لیے 12 ہفتے۔"))
        c1, c2 = st.columns(2)
        adoption = c1.toggle(L("Adoption or surrogacy", "गोद लेना या सरोगेसी", "گود لینا یا سروگیسی"))
        due = c1.date_input(L("Due date (or date the baby comes home)", "नियत तारीख़ (या बच्चे के घर आने की तारीख़)",
                              "مقررہ تاریخ (یا بچے کے گھر آنے کی تاریخ)"), value=date.today() + timedelta(days=120))
        before = 0 if adoption else c2.slider(L("Weeks of leave before the due date", "नियत तारीख़ से पहले छुट्टी के हफ़्ते",
                                                "مقررہ تاریخ سے پہلے چھٹی کے ہفتے"), 0, 8, 8)
        days = c2.number_input(L("Days you worked there in the last 12 months", "पिछले 12 महीनों में वहाँ काम के दिन",
                                 "پچھلے 12 مہینوں میں وہاں کام کے دن"), 0, 366, 200)
        p = tools.maternity_plan(due, before, int(days), adoption)
        ui.stats([(L("Leave starts", "छुट्टी शुरू", "چھٹی شروع"), p.start.strftime("%d %b %Y")),
                  (L("Leave ends", "छुट्टी ख़त्म", "چھٹی ختم"), p.end.strftime("%d %b %Y")),
                  (L("Back to work", "काम पर वापसी", "کام پر واپسی"), p.back_to_work.strftime("%d %b %Y")),
                  (L("Paid weeks", "सवेतन हफ़्ते", "تنخواہ والے ہفتے"), p.weeks)])
        if not p.eligible:
            st.warning(L("You need at least 80 days of work in the last 12 months for paid leave. You can still ask for unpaid "
                         "leave, and you cannot be dismissed for being pregnant.",
                         "सवेतन छुट्टी के लिए पिछले 12 महीनों में कम से कम 80 दिन काम ज़रूरी है। आप फिर भी बिना वेतन छुट्टी माँग सकती हैं, और "
                         "गर्भवती होने पर आपको नौकरी से नहीं निकाला जा सकता।",
                         "تنخواہ والی چھٹی کے لیے پچھلے 12 مہینوں میں کم از کم 80 دن کام ضروری ہے۔ آپ پھر بھی بغیر تنخواہ چھٹی مانگ سکتی ہیں، اور "
                         "حاملہ ہونے پر آپ کو نوکری سے نہیں نکالا جا سکتا۔"))
        ui.steps([L("Give written notice to your employer, with the date you will start leave.",
                    "नियोक्ता को लिखित सूचना दें, जिसमें छुट्टी शुरू होने की तारीख़ हो।", "آجر کو تحریری اطلاع دیں، جس میں چھٹی شروع ہونے کی تاریخ ہو۔"),
                  L("Workplaces with 50 or more employees must have a crèche you can visit four times a day.",
                    "50 या ज़्यादा कर्मचारियों वाली जगहों पर क्रेच ज़रूरी है, जहाँ आप दिन में चार बार जा सकती हैं।",
                    "50 یا زیادہ ملازمین والی جگہوں پر کریش ضروری ہے، جہاں آپ دن میں چار بار جا سکتی ہیں۔"),
                  L("After leave you can ask to work from home if the work allows it.",
                    "छुट्टी के बाद, अगर काम की प्रकृति इजाज़त दे, तो आप घर से काम माँग सकती हैं।",
                    "چھٹی کے بعد، اگر کام کی نوعیت اجازت دے، تو آپ گھر سے کام مانگ سکتی ہیں۔"),
                  L("Not a salaried employee? PMMVY gives ₹5,000 for the first child and ₹6,000 if the second child is a girl.",
                    "वेतनभोगी कर्मचारी नहीं हैं? PMMVY पहले बच्चे पर ₹5,000 और दूसरी संतान बेटी होने पर ₹6,000 देती है।",
                    "تنخواہ دار ملازم نہیں ہیں؟ PMMVY پہلے بچے پر ₹5,000 اور دوسری اولاد بیٹی ہونے پر ₹6,000 دیتی ہے۔")], numbered=False)
        st.page_link(ui.PAGES["letters"], label=L("Write the leave notice", "छुट्टी की सूचना लिखें", "چھٹی کی اطلاع لکھیں"),
                     icon=":material/edit_document:")
