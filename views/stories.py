import streamlit as st

from hausla import services, ui

t, L = ui.t, ui.L
band = ui.band()
db = ui.db()
CATS = {"courage": L("Courage", "हिम्मत", "ہمت"), "work": L("Work", "काम", "کام"), "study": L("Studies", "पढ़ाई", "پڑھائی"),
        "business": L("Business", "व्यवसाय", "کاروبار"), "health": L("Health", "सेहत", "صحت"), "family": L("Family", "परिवार", "خاندان"),
        "other": L("Other", "अन्य", "دیگر")}

ui.hero(t("nav_stories"),
        L("Real stories from women and girls who found their courage. Read, cheer, and share your own, with or without your name.",
          "उन महिलाओं और लड़कियों की सच्ची कहानियाँ जिन्होंने अपनी हिम्मत पाई। पढ़ें, हौसला बढ़ाएँ, और अपनी कहानी साझा करें, नाम के साथ या बिना।",
          "ان خواتین اور لڑکیوں کی سچی کہانیاں جنہوں نے اپنی ہمت پائی۔ پڑھیں، حوصلہ بڑھائیں، اور اپنی کہانی شیئر کریں، نام کے ساتھ یا بغیر۔"))
tabs = st.tabs([L("Read", "पढ़ें", "پڑھیں"), L("Share my story", "मेरी कहानी साझा करें", "میری کہانی شیئر کریں")])

with tabs[0]:
    cat = st.segmented_control(L("Topic", "विषय", "موضوع"), list(CATS), format_func=CATS.get, key="st_cat")
    rows = services.stories(db, cat)
    if not rows:
        st.info(L("No stories here yet. Yours could be the first.", "यहाँ अभी कोई कहानी नहीं। पहली कहानी आपकी हो सकती है।",
                  "یہاں ابھی کوئی کہانی نہیں۔ پہلی کہانی آپ کی ہو سکتی ہے۔"))
    for s in rows:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(s['title'])}** " + ui.pill(CATS.get(s["cat"], s["cat"])), unsafe_allow_html=True)
            st.caption((s.get("by") or L("Anonymous", "गुमनाम", "گمنام")) + f" · {s.get('created', '')[:10]}")
            st.markdown(f'<div dir="auto">{ui.esc(s["body"]).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
            c1, c2 = st.columns([1, 4])
            if ui.signed_in():
                if c1.button(str(s.get("cheers", 0)), key=f"ch_{s['id']}", icon=":material/favorite:", help=L("Cheer", "हौसला बढ़ाएँ", "حوصلہ بڑھائیں")):
                    services.cheer(db, ui.uid(), s["id"])
                    st.rerun()
            else:
                c1.caption(f":material/favorite: {s.get('cheers', 0)}")
            with c2:
                ui.report_button("stories", s["id"], key=f"s_{s['id']}")

with tabs[1]:
    p = ui.need_profile(L("Sign in to share your story.", "अपनी कहानी साझा करने के लिए साइन इन करें।", "اپنی کہانی شیئر کرنے کے لیے سائن ان کریں۔"))
    if p:
        if band == "13-17":
            st.caption(L("Stories from girls under 18 are always shared without a name.", "18 से कम उम्र की लड़कियों की कहानियाँ हमेशा बिना नाम के साझा होती हैं।",
                         "18 سے کم عمر کی لڑکیوں کی کہانیاں ہمیشہ بغیر نام کے شیئر ہوتی ہیں۔"))
        with st.form("story", clear_on_submit=True):
            title = st.text_input(L("Title", "शीर्षक", "عنوان"), max_chars=100)
            cat = st.selectbox(L("Topic", "विषय", "موضوع"), list(CATS), format_func=CATS.get)
            body = st.text_area(L("Your story (at least 80 characters). Leave out phone numbers, addresses and other people's names.",
                                  "आपकी कहानी (कम से कम 80 अक्षर)। फ़ोन नंबर, पते और दूसरों के नाम न लिखें।",
                                  "آپ کی کہانی (کم از کم 80 حروف)۔ فون نمبر، پتے اور دوسروں کے نام نہ لکھیں۔"), height=220, max_chars=4000)
            anon = st.checkbox(L("Share without my name", "मेरे नाम के बिना साझा करें", "میرے نام کے بغیر شیئر کریں"), value=True)
            go = st.form_submit_button(t("send_review"), type="primary")
        if go and ui.use_post():
            try:
                row = services.add_story(db, ui.uid(), p, {"title": title, "body": body, "cat": cat, "anon": anon})
                st.success(t("sent_for_review"))
                if row.get("flagged"):
                    ui.safe_note(L("We hear you.", "हम आपकी बात सुन रहे हैं।", "ہم آپ کی بات سن رہے ہیں۔"),
                                 L("If you are thinking of hurting yourself, please call Tele-MANAS 14416 now. It is free and open all day and night.",
                                   "अगर आप ख़ुद को नुक़सान पहुँचाने की सोच रही हैं, तो कृपया अभी टेली-मानस 14416 पर कॉल करें। यह मुफ़्त है और दिन-रात खुला है।",
                                   "اگر آپ خود کو نقصان پہنچانے کا سوچ رہی ہیں، تو براہِ کرم ابھی ٹیلی مانس 14416 پر کال کریں۔ یہ مفت ہے اور دن رات کھلا ہے۔"))
                    ui.helplines(["14416", "112"] + (["1098"] if band == "13-17" else []))
            except services.Problem as exc:
                ui.problem(exc)
