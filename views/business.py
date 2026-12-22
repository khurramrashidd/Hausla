import streamlit as st

from hausla import ai, content, services, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
teen = band == "13-17"
db = ui.db()

CATS = {"food": L("Food", "खाना", "کھانا"), "tailoring": L("Tailoring and clothes", "सिलाई और कपड़े", "سلائی اور کپڑے"),
        "beauty": L("Beauty and mehendi", "ब्यूटी और मेहंदी", "بیوٹی اور مہندی"), "crafts": L("Crafts and jewellery", "हस्तशिल्प और गहने", "دستکاری اور زیورات"),
        "farming": L("Farming and dairy", "खेती और डेयरी", "کھیتی اور ڈیری"), "retail": L("Shop", "दुकान", "دکان"),
        "services": L("Services", "सेवाएँ", "خدمات"), "tech": L("Tech and online", "टेक और ऑनलाइन", "ٹیک اور آن لائن"),
        "health": L("Health and care", "सेहत और देखभाल", "صحت اور دیکھ بھال"), "education": L("Tuition and training", "ट्यूशन और ट्रेनिंग", "ٹیوشن اور تربیت"),
        "other": L("Other", "अन्य", "دیگر")}
missing = [c for c in services.BUSINESS_CATS if c not in CATS]
CATS.update({c: c.title() for c in missing})

ui.hero(t("nav_business"),
        L("A directory of women-led businesses, a simple business plan, ideas that fit your skills, and loans made for women.",
          "महिलाओं के नेतृत्व वाले व्यवसायों की सूची, एक आसान व्यवसाय योजना, आपके कौशल के हिसाब से विचार, और महिलाओं के लिए बने ऋण।",
          "خواتین کی قیادت والے کاروباروں کی فہرست، ایک آسان کاروباری منصوبہ، آپ کے ہنر کے مطابق خیالات، اور خواتین کے لیے بنے قرض۔"))

names = [L("Directory", "सूची", "فہرست"), L("Ideas", "विचार", "خیالات"), L("Business plan", "व्यवसाय योजना", "کاروباری منصوبہ"),
         L("Loans and schemes", "ऋण और योजनाएँ", "قرض اور اسکیمیں")]
if not teen:
    names.insert(1, L("List my business", "मेरा व्यवसाय जोड़ें", "میرا کاروبار شامل کریں"))
tabs = st.tabs(names)
i_ideas = 2 if not teen else 1

with tabs[0]:
    c1, c2, c3 = st.columns(3)
    cat = c1.selectbox(L("Kind", "प्रकार", "قسم"), [""] + list(services.BUSINESS_CATS), format_func=lambda c: CATS.get(c) or t("all"))
    city = c2.text_input(L("City", "शहर", "شہر"), key="biz_city", max_chars=40)
    q = c3.text_input(L("Search", "खोजें", "تلاش"), key="biz_q", max_chars=60)
    rows = services.businesses(db, cat or None, city, q)
    if not rows:
        st.info(L("No businesses here yet. Be the first to list yours.", "यहाँ अभी कोई व्यवसाय नहीं है। अपना सबसे पहले जोड़ें।",
                  "یہاں ابھی کوئی کاروبار نہیں۔ اپنا سب سے پہلے شامل کریں۔"))
    cols = st.columns(2)
    for i, b in enumerate(rows):
        with cols[i % 2], st.container(border=True):
            st.markdown(f"**{ui.esc(b['name'])}** " + ui.pill(CATS.get(b["cat"], b["cat"])) +
                        (ui.pill(L("Online", "ऑनलाइन", "آن لائن"), "open") if b.get("online") else ""), unsafe_allow_html=True)
            st.caption(f"{b.get('city') or ''} · {L('by', 'संचालक', 'از')} {b['owner']}")
            st.write(b["about"])
            if b.get("contact"):
                st.caption(L("Contact", "संपर्क", "رابطہ") + f": {b['contact']}")
            if b.get("site"):
                st.link_button(L("Website", "वेबसाइट", "ویب سائٹ"), b["site"], icon=":material/open_in_new:")
            ui.report_button("businesses", b["id"], key=f"biz_{b['id']}")
    st.caption(L("Listings are checked by Hausla before they appear. Always meet in public and pay safely.",
                 "सूची में दिखने से पहले हौसला जाँच करता है। हमेशा सार्वजनिक जगह मिलें और सुरक्षित भुगतान करें।",
                 "فہرست میں آنے سے پہلے حوصلہ جانچ کرتا ہے۔ ہمیشہ عوامی جگہ ملیں اور محفوظ ادائیگی کریں۔"))

if not teen:
    with tabs[1]:
        p = ui.need_profile(L("Sign in to list your business.", "अपना व्यवसाय जोड़ने के लिए साइन इन करें।", "اپنا کاروبار شامل کرنے کے لیے سائن ان کریں۔"))
        if p:
            with st.form("biz_add", clear_on_submit=True):
                name = st.text_input(L("Business name", "व्यवसाय का नाम", "کاروبار کا نام"), max_chars=80)
                c1, c2 = st.columns(2)
                cat = c1.selectbox(L("Kind", "प्रकार", "قسم"), list(services.BUSINESS_CATS), format_func=CATS.get)
                city = c2.text_input(L("City", "शहर", "شہر"), value=p.get("city", ""), max_chars=40)
                about = st.text_area(L("What do you sell or offer?", "आप क्या बेचती या देती हैं?", "آپ کیا بیچتی یا دیتی ہیں؟"), max_chars=600)
                contact = st.text_input(L("Public contact (shop phone, WhatsApp business or email)", "सार्वजनिक संपर्क (दुकान का फ़ोन, व्हाट्सऐप बिज़नेस या ईमेल)",
                                          "عوامی رابطہ (دکان کا فون، واٹس ایپ بزنس یا ای میل)"), max_chars=80)
                site = st.text_input(L("Website or online shop (https://...)", "वेबसाइट या ऑनलाइन दुकान (https://...)", "ویب سائٹ یا آن لائن دکان (https://...)"),
                                     max_chars=200)
                online = st.checkbox(L("I sell online or deliver anywhere", "मैं ऑनलाइन बेचती हूँ या कहीं भी पहुँचाती हूँ", "میں آن لائن بیچتی ہوں یا کہیں بھی پہنچاتی ہوں"))
                st.caption(L("The contact you give here is public. Use a business number, not your personal one.",
                             "यहाँ दिया संपर्क सार्वजनिक है। निजी नहीं, व्यवसाय का नंबर दें।", "یہاں دیا رابطہ عوامی ہے۔ ذاتی نہیں، کاروبار کا نمبر دیں۔"))
                go = st.form_submit_button(t("send_review"), type="primary")
            if go and ui.use_post():
                try:
                    services.add_business(db, ui.uid(), p, {"name": name, "cat": cat, "city": city, "about": about, "contact": contact,
                                                            "site": site, "online": online})
                    st.success(t("sent_for_review"))
                except services.Problem as exc:
                    ui.problem(exc)

with tabs[i_ideas]:
    with st.form("ideas"):
        interests = st.text_input(L("What do you enjoy or know well?", "आपको क्या पसंद है या अच्छे से आता है?", "آپ کو کیا پسند ہے یا اچھی طرح آتا ہے؟"),
                                  placeholder=L("cooking, sewing, teaching, phones...", "खाना बनाना, सिलाई, पढ़ाना, फ़ोन...", "کھانا پکانا، سلائی، پڑھانا، فون..."),
                                  max_chars=300)
        budget = st.number_input(L("Money you can start with (₹)", "शुरू करने के लिए पैसे (₹)", "شروع کرنے کے لیے پیسے (₹)"), 0, 10000000, 5000, step=1000)
        go = st.form_submit_button(L("Suggest ideas", "विचार सुझाएँ", "خیالات تجویز کریں"), type="primary", icon=":material/lightbulb:")
    if go:
        with st.spinner(t("thinking")):
            ui.show_answer(ai.business_ideas(interests, int(budget), ui.lang(), band, allow_cloud=ui.ai_gate()), key="ideas")

with tabs[i_ideas + 1]:
    with st.form("plan"):
        d = {"idea": st.text_input(L("Your business idea", "आपका व्यवसाय विचार", "آپ کا کاروباری خیال"), max_chars=200),
             "city": st.text_input(L("Where", "कहाँ", "کہاں"), max_chars=60),
             "customers": st.text_input(L("Who will buy?", "कौन ख़रीदेगा?", "کون خریدے گا؟"), max_chars=200),
             "money": st.number_input(L("Starting money (₹)", "शुरुआती पैसा (₹)", "ابتدائی پیسہ (₹)"), 0, 100000000, 10000, step=1000),
             "price": st.text_input(L("Price idea", "क़ीमत का अंदाज़ा", "قیمت کا اندازہ"), max_chars=100),
             "skills": st.text_input(L("Your skills", "आपके कौशल", "آپ کے ہنر"), max_chars=200)}
        go = st.form_submit_button(L("Make my plan", "मेरी योजना बनाएँ", "میرا منصوبہ بنائیں"), type="primary", icon=":material/assignment:")
    if go:
        with st.spinner(t("thinking")):
            ui.show_answer(ai.business_plan(d, ui.lang(), band, allow_cloud=ui.ai_gate()), key="plan")

with tabs[i_ideas + 2]:
    for s in content.find_schemes(band if band != "13-17" else "18-25", ["business", "shg"]):
        with st.container(border=True):
            st.markdown(f"**{tr(s['name'])}**")
            st.write(tr(s["benefit"]))
            st.link_button(L("Official website", "आधिकारिक वेबसाइट", "سرکاری ویب سائٹ"), s["link"], icon=":material/open_in_new:")
