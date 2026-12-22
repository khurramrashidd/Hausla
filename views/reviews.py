import streamlit as st

from hausla import services, ui

t, L = ui.t, ui.L
band = ui.band()
db = ui.db()
KEYS = {"safety": L("Safe from harassment", "उत्पीड़न से सुरक्षित", "ہراسانی سے محفوظ"), "pay": L("Fair pay", "बराबर वेतन", "برابر تنخواہ"),
        "leave": L("Maternity and leave", "मातृत्व और छुट्टी", "زچگی اور چھٹی"), "respect": L("Respect and growth", "सम्मान और तरक़्क़ी", "عزت اور ترقی")}

ui.hero(t("nav_reviews"),
        L("Anonymous ratings by women, on what matters: safety, fair pay, maternity support and respect. No names are ever shown.",
          "महिलाओं की गुमनाम रेटिंग, जो मायने रखता है उस पर: सुरक्षा, बराबर वेतन, मातृत्व सहायता और सम्मान। कभी कोई नाम नहीं दिखता।",
          "خواتین کی گمنام ریٹنگ، جو اہم ہے اس پر: حفاظت، برابر تنخواہ، زچگی میں مدد اور عزت۔ کبھی کوئی نام نہیں دکھتا۔"))
tabs = st.tabs([L("Company scores", "कंपनी स्कोर", "کمپنی اسکور"), L("Rate my workplace", "मेरे कार्यस्थल को रेट करें", "میری کام کی جگہ کو ریٹ کریں")])

with tabs[0]:
    q = st.text_input(L("Search a company", "कंपनी खोजें", "کمپنی تلاش کریں"), key="rv_q", max_chars=80)
    rows = services.company_scores(db, q)
    if not rows:
        st.info(L("No ratings yet.", "अभी कोई रेटिंग नहीं।", "ابھی کوئی ریٹنگ نہیں۔"))
    for c in rows:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(c['company'])}** · {c['overall']} / 5 · " +
                        L(f"{c['count']} ratings", f"{c['count']} रेटिंग", f"{c['count']} ریٹنگز"))
            st.markdown("".join(f'<div class="hs-bar"><span>{ui.esc(KEYS[k])}</span><div class="track"><span style="width:{v / 5 * 100:.0f}%;'
                                f'background:{"#11845c" if v >= 4 else "#F2A93B" if v >= 3 else "#b42318"}"></span></div>'
                                f'<span class="v">{v}</span></div>' for k, v in c["avg"].items()), unsafe_allow_html=True)
            if c["count"] < 3:
                st.caption(L("Fewer than 3 ratings: read with care.", "3 से कम रेटिंग: सावधानी से पढ़ें।", "3 سے کم ریٹنگز: احتیاط سے پڑھیں۔"))
            for cm in c["comments"]:
                st.markdown(f'<div class="hs-step" dir="auto">{ui.esc(cm["text"])}<br><span class="hs-pill">'
                            f'{ui.esc(" · ".join(x for x in (cm["role"], cm["city"]) if x) or L("Anonymous", "गुमनाम", "گمنام"))}</span></div>',
                            unsafe_allow_html=True)
                ui.report_button("reviews", cm["id"], key=f"rv_{cm['id']}")

with tabs[1]:
    if band == "13-17":
        st.info(L("Workplace ratings are for women aged 18 and over.", "कार्यस्थल रेटिंग 18 साल और उससे ज़्यादा उम्र की महिलाओं के लिए है।",
                  "کام کی جگہ کی ریٹنگ 18 سال اور اس سے زیادہ عمر کی خواتین کے لیے ہے۔"))
    else:
        p = ui.need_profile(L("Sign in to rate a workplace. Your rating never shows your name.", "कार्यस्थल रेट करने के लिए साइन इन करें। आपकी रेटिंग में कभी आपका नाम नहीं दिखता।",
                              "کام کی جگہ ریٹ کرنے کے لیے سائن ان کریں۔ آپ کی ریٹنگ میں کبھی آپ کا نام نہیں دکھتا۔"))
        if p:
            with st.form("review", clear_on_submit=True):
                company = st.text_input(L("Company", "कंपनी", "کمپنی"), max_chars=80)
                c1, c2 = st.columns(2)
                city = c1.text_input(L("City (optional)", "शहर (वैकल्पिक)", "شہر (اختیاری)"), max_chars=40)
                role = c2.text_input(L("Your kind of role (optional)", "आपका पद का प्रकार (वैकल्पिक)", "آپ کے عہدے کی قسم (اختیاری)"), max_chars=40)
                scores = {k: st.slider(v, 1, 5, 3) for k, v in KEYS.items()}
                text = st.text_area(L("A few words (optional). Do not name people. Comments are checked before they appear.",
                                      "कुछ शब्द (वैकल्पिक)। लोगों के नाम न लिखें। टिप्पणियाँ दिखने से पहले जाँची जाती हैं।",
                                      "چند الفاظ (اختیاری)۔ لوگوں کے نام نہ لکھیں۔ تبصرے نظر آنے سے پہلے جانچے جاتے ہیں۔"), max_chars=800)
                go = st.form_submit_button(L("Send my rating", "मेरी रेटिंग भेजें", "میری ریٹنگ بھیجیں"), type="primary")
            if go and ui.use_post():
                try:
                    services.add_review(db, ui.uid(), p, {"company": company, "city": city, "role": role, "text": text, **scores})
                    st.success(L("Thank you. Your scores count now; any comment will appear after a check.",
                                 "धन्यवाद। आपके स्कोर अभी गिने गए; कोई टिप्पणी जाँच के बाद दिखेगी।",
                                 "شکریہ۔ آپ کے اسکور ابھی شمار ہو گئے؛ کوئی تبصرہ جانچ کے بعد نظر آئے گا۔"))
                except services.Problem as exc:
                    ui.problem(exc)
            ui.note(L("Facing harassment at work right now? Use the POSH guide and complaint letter, or SHe-Box.",
                      "अभी काम पर उत्पीड़न झेल रही हैं? POSH गाइड और शिकायत पत्र, या SHe-Box इस्तेमाल करें।",
                      "ابھی کام پر ہراسانی کا سامنا ہے؟ POSH گائیڈ اور شکایتی خط، یا SHe-Box استعمال کریں۔"))
            st.link_button("SHe-Box", "https://shebox.wcd.gov.in", icon=":material/open_in_new:")
