import streamlit as st

from hausla import components, content, tools, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
teen = band == "13-17"
g = content.guides()

ui.hero(t("nav_money"),
        L("Plan your money, save for a goal, grow savings for your daughter, check a loan, spot scams and start a self-help group.",
          "अपने पैसे की योजना बनाएँ, किसी लक्ष्य के लिए बचत करें, बेटी के लिए बचत बढ़ाएँ, ऋण जाँचें, धोखे पहचानें और स्वयं सहायता समूह शुरू करें।",
          "اپنے پیسے کی منصوبہ بندی کریں، کسی مقصد کے لیے بچت کریں، بیٹی کے لیے بچت بڑھائیں، قرض جانچیں، دھوکے پہچانیں اور سیلف ہیلپ گروپ شروع کریں۔"))
st.caption(L("Your budget and goal stay only in this browser on this device. Hausla never sees them.",
             "आपका बजट और लक्ष्य सिर्फ़ इसी डिवाइस के इस ब्राउज़र में रहते हैं। हौसला इन्हें कभी नहीं देखता।",
             "آپ کا بجٹ اور ہدف صرف اسی ڈیوائس کے اس براؤزر میں رہتے ہیں۔ حوصلہ انہیں کبھی نہیں دیکھتا۔"))

CATS = {"food": L("Food and groceries", "खाना और राशन", "کھانا اور راشن"), "rent": L("Rent or home loan", "किराया या होम लोन", "کرایہ یا ہوم لون"),
        "transport": L("Travel", "आना-जाना", "آنا جانا"), "school": L("School and studies", "स्कूल और पढ़ाई", "اسکول اور پڑھائی"),
        "health": L("Health and medicine", "सेहत और दवा", "صحت اور دوا"), "phone": L("Phone, internet, electricity", "फ़ोन, इंटरनेट, बिजली",
                                                                                               "فون، انٹرنیٹ، بجلی"),
        "loans": L("Loan repayments", "ऋण की किस्तें", "قرض کی قسطیں"), "savings": L("Savings", "बचत", "بچت"),
        "other": L("Everything else", "बाक़ी सब", "باقی سب")}

names = [L("Budget", "बजट", "بجٹ"), L("Savings goal", "बचत लक्ष्य", "بچت کا ہدف"), L("Money quiz", "पैसे की क्विज़", "پیسے کا کوئز"),
         L("Scams", "धोखाधड़ी", "دھوکہ دہی")]
if not teen:
    names += [L("Daughter's savings (SSY)", "बेटी की बचत (SSY)", "بیٹی کی بچت (SSY)"), L("Loan check", "ऋण जाँच", "قرض جانچ"),
              L("Self-help groups", "स्वयं सहायता समूह", "سیلف ہیلپ گروپ")]
tabs = st.tabs(names)

# ------------------------------------------------------------------ budget (on device)
with tabs[0]:
    saved, loaded = components.device_data("budget", {})
    label = L("Pocket money a month (₹)", "महीने का जेब ख़र्च (₹)", "مہینے کا جیب خرچ (₹)") if teen else \
        L("Money that comes in each month (₹)", "हर महीने आने वाला पैसा (₹)", "ہر مہینے آنے والا پیسہ (₹)")
    with st.form("budget"):
        income = st.number_input(label, min_value=0, step=500, value=int(saved.get("income", 0)))
        cols = st.columns(3)
        spends = {k: cols[i % 3].number_input(v, min_value=0, step=100, value=int(saved.get("spends", {}).get(k, 0)), key=f"b_{k}_{int(loaded)}")
                  for i, (k, v) in enumerate(CATS.items())}
        c1, c2 = st.columns(2)
        save = c1.form_submit_button(L("Work it out and keep on this device", "हिसाब लगाएँ और इस डिवाइस पर रखें",
                                       "حساب لگائیں اور اس ڈیوائس پر رکھیں"), type="primary", icon=":material/calculate:")
        forget = c2.form_submit_button(L("Forget my budget", "मेरा बजट भूल जाएँ", "میرا بجٹ بھول جائیں"), icon=":material/delete:")
    if save:
        components.device_save("budget", {"income": income, "spends": spends})
        st.rerun()
    if forget:
        components.device_save("budget", None)
        st.rerun()
    if income:
        b = tools.budget_summary(income, spends)
        ui.stats([(L("Comes in", "आमदनी", "آمدنی"), ui.rupees(b["income"])), (L("Goes out", "ख़र्च", "خرچ"), ui.rupees(b["spent"])),
                  (L("Left over", "बचा", "باقی"), ui.rupees(b["left"])), (L("Saving", "बचत", "بچت"), f"{b['saving_pct']}%")])
        if b["left"] < 0:
            st.warning(L("You spend more than comes in. Look at the biggest cost first.",
                         "आप आमदनी से ज़्यादा ख़र्च कर रही हैं। सबसे बड़े ख़र्च को पहले देखें।",
                         "آپ آمدنی سے زیادہ خرچ کر رہی ہیں۔ سب سے بڑے خرچ کو پہلے دیکھیں۔"))
        elif b["saving_pct"] < 10:
            st.info(L("Try to save at least 1 rupee of every 10. Even ₹100 a month in a post office RD grows.",
                      "हर 10 में से कम से कम 1 रुपया बचाने की कोशिश करें। डाकघर RD में महीने के ₹100 भी बढ़ते हैं।",
                      "ہر 10 میں سے کم از کم 1 روپیہ بچانے کی کوشش کریں۔ ڈاک خانے RD میں مہینے کے ₹100 بھی بڑھتے ہیں۔"))
        else:
            st.success(L("Good saving habit. Keep an emergency fund of 3 to 6 months of costs.",
                         "बचत की अच्छी आदत। 3 से 6 महीने के ख़र्च जितना आपात कोष रखें।",
                         "بچت کی اچھی عادت۔ 3 سے 6 مہینے کے خرچ جتنا ہنگامی فنڈ رکھیں۔"))
        if b["biggest"]:
            st.caption(L("Biggest cost", "सबसे बड़ा ख़र्च", "سب سے بڑا خرچ") + f": {CATS[b['biggest']]}")

# ------------------------------------------------------------------ savings goal (on device)
with tabs[1]:
    goal_saved, _ = components.device_data("goal", {})
    with st.form("goal"):
        what = st.text_input(L("What are you saving for?", "आप किसके लिए बचत कर रही हैं?", "آپ کس لیے بچت کر رہی ہیں؟"),
                             value=goal_saved.get("what", ""), max_chars=60)
        c1, c2 = st.columns(2)
        amount = c1.number_input(L("Goal (₹)", "लक्ष्य (₹)", "ہدف (₹)"), min_value=0, step=1000, value=int(goal_saved.get("amount", 10000)))
        months = c2.number_input(L("In how many months?", "कितने महीनों में?", "کتنے مہینوں میں؟"), 1, 360, int(goal_saved.get("months", 12)))
        already = c1.number_input(L("Already saved (₹)", "पहले से बचाए (₹)", "پہلے سے بچائے (₹)"), min_value=0, step=500,
                                  value=int(goal_saved.get("already", 0)))
        rate = c2.number_input(L("Interest a year (%)", "सालाना ब्याज (%)", "سالانہ سود (%)"), 0.0, 20.0,
                               float(goal_saved.get("rate", 6.7)), step=0.1)
        ok = st.form_submit_button(L("Plan it", "योजना बनाएँ", "منصوبہ بنائیں"), type="primary")
    if ok:
        components.device_save("goal", {"what": what, "amount": amount, "months": months, "already": already, "rate": rate})
        st.rerun()
    need = tools.monthly_saving_needed(amount, months, rate, already)
    st.markdown(L(f"Save **{ui.rupees(need)} a month** to reach {ui.rupees(amount)} in {months} months.",
                  f"{months} महीनों में {ui.rupees(amount)} तक पहुँचने के लिए **हर महीने {ui.rupees(need)}** बचाएँ।",
                  f"{months} مہینوں میں {ui.rupees(amount)} تک پہنچنے کے لیے **ہر مہینے {ui.rupees(need)}** بچائیں۔"))
    st.progress(min(1.0, already / amount) if amount else 0.0)
    st.caption(L("A post office recurring deposit (RD) is safe for monthly saving.", "महीने की बचत के लिए डाकघर का आवर्ती जमा (RD) सुरक्षित है।",
                 "مہینے کی بچت کے لیے ڈاک خانے کا ریکرنگ ڈپازٹ (RD) محفوظ ہے۔"))

# ------------------------------------------------------------------ quiz
with tabs[2]:
    score = 0
    answered = 0
    for i, q in enumerate(g["quiz"]):
        pick = st.radio(tr(q["q"]), [True, False], index=None, horizontal=True, key=f"quiz_{i}",
                        format_func=lambda v: L("True", "सही", "درست") if v else L("False", "ग़लत", "غلط"))
        if pick is not None:
            answered += 1
            if pick == q["a"]:
                score += 1
                st.success(tr(q["why"]))
            else:
                st.error(tr(q["why"]))
    if answered == len(g["quiz"]):
        st.markdown(f"### {score} / {len(g['quiz'])}")

# ------------------------------------------------------------------ scams
with tabs[3]:
    ui.steps(g["scams"], numbered=False)
    ui.helplines(["1930"])
    st.caption(L("Lost money to fraud? Call 1930 within the first hour; the bank can often freeze it.",
                 "धोखे में पैसे गए? पहले घंटे के भीतर 1930 पर कॉल करें; बैंक अक्सर पैसे रोक सकता है।",
                 "دھوکے میں پیسے گئے؟ پہلے گھنٹے کے اندر 1930 پر کال کریں؛ بینک اکثر پیسے روک سکتا ہے۔"))

if not teen:
    # -------------------------------------------------------------- SSY
    with tabs[4]:
        c1, c2 = st.columns(2)
        yearly = c1.number_input(L("Deposit each year (₹250 to ₹1.5 lakh)", "हर साल जमा (₹250 से ₹1.5 लाख)", "ہر سال جمع (₹250 سے ₹1.5 لاکھ)"),
                                 250, 150000, 12000, step=1000)
        age = c2.slider(L("Daughter's age now", "बेटी की अभी की उम्र", "بیٹی کی ابھی کی عمر"), 0, 9, 2)
        s = tools.ssy_projection(yearly, age)
        ui.stats([(L("You deposit", "आप जमा करेंगी", "آپ جمع کریں گی"), ui.rupees(s["deposited"])),
                  (L("Interest earned", "ब्याज", "سود"), ui.rupees(s["interest"])),
                  (L("She gets at 21 years", "21 साल पर मिलेगा", "21 سال پر ملے گا"), ui.rupees(s["maturity"])),
                  (L("Her age then", "तब उसकी उम्र", "تب اس کی عمر"), s["maturity_age"])])
        st.caption(L("At 8.2% a year (October to December 2026). The rate is set every quarter, so the real amount will differ. "
                     "Deposits run for 15 years; up to half can be taken out for studies after she turns 18.",
                     "8.2% सालाना पर (अक्टूबर से दिसंबर 2026)। दर हर तिमाही तय होती है, इसलिए असल रक़म अलग होगी। जमा 15 साल तक चलता है; "
                     "18 साल के बाद पढ़ाई के लिए आधा तक निकाल सकते हैं।",
                     "8.2% سالانہ پر (اکتوبر سے دسمبر 2026)۔ شرح ہر سہ ماہی طے ہوتی ہے، اس لیے اصل رقم مختلف ہوگی۔ جمع 15 سال تک چلتا ہے؛ "
                     "18 سال کے بعد پڑھائی کے لیے آدھا تک نکال سکتے ہیں۔"))

    # -------------------------------------------------------------- EMI
    with tabs[5]:
        c1, c2, c3 = st.columns(3)
        amt = c1.number_input(L("Loan (₹)", "ऋण (₹)", "قرض (₹)"), 1000, 20000000, 50000, step=5000)
        rate = c2.number_input(L("Interest a year (%)", "सालाना ब्याज (%)", "سالانہ سود (%)"), 0.0, 60.0, 12.0, step=0.5)
        months = c3.number_input(L("Months", "महीने", "مہینے"), 1, 360, 24)
        e = tools.emi(amt, rate, int(months))
        ui.stats([(L("Monthly EMI", "मासिक EMI", "ماہانہ EMI"), ui.rupees(e["emi"])), (L("Total interest", "कुल ब्याज", "کل سود"),
                  ui.rupees(e["interest"])), (L("Total you pay", "कुल भुगतान", "کل ادائیگی"), ui.rupees(e["total"]))])
        if rate >= 24:
            st.warning(L("This rate is very high. SHG bank loans and Mudra loans usually cost much less. Avoid apps that ask for "
                         "your contacts or photos.",
                         "यह दर बहुत ज़्यादा है। SHG बैंक ऋण और मुद्रा ऋण आमतौर पर बहुत सस्ते होते हैं। उन ऐप्स से बचें जो आपके संपर्क या तस्वीरें माँगें।",
                         "یہ شرح بہت زیادہ ہے۔ SHG بینک قرض اور مدرا قرض عام طور پر بہت سستے ہوتے ہیں۔ ان ایپس سے بچیں جو آپ کے رابطے یا تصاویر مانگیں۔"))

    # -------------------------------------------------------------- SHG corner
    with tabs[6]:
        st.markdown(L("A self-help group (SHG) is 10 to 20 women who save together, lend to each other and can get bank loans "
                      "without security. Under DAY-NRLM, groups can get collateral-free loans up to ₹20 lakh.",
                      "स्वयं सहायता समूह (SHG) 10 से 20 महिलाओं का समूह है जो साथ बचत करती हैं, एक-दूसरे को उधार देती हैं और बिना गारंटी बैंक ऋण "
                      "पा सकती हैं। DAY-NRLM के तहत समूहों को ₹20 लाख तक बिना गारंटी ऋण मिल सकता है।",
                      "سیلف ہیلپ گروپ (SHG) 10 سے 20 خواتین کا گروپ ہے جو ساتھ بچت کرتی ہیں، ایک دوسرے کو ادھار دیتی ہیں اور بغیر ضمانت بینک قرض "
                      "لے سکتی ہیں۔ DAY-NRLM کے تحت گروپوں کو ₹20 لاکھ تک بغیر ضمانت قرض مل سکتا ہے۔"))
        ui.steps(g["shg_steps"])
        st.markdown(f"#### {L('Group savings calculator', 'समूह बचत कैलकुलेटर', 'گروپ بچت کیلکولیٹر')}")
        c1, c2, c3 = st.columns(3)
        members = c1.number_input(L("Members", "सदस्य", "اراکین"), 5, 30, 12)
        each = c2.number_input(L("Each saves ₹/month", "हर सदस्य ₹/माह", "ہر رکن ₹/ماہ"), 10, 10000, 200, step=10)
        span = c3.number_input(L("Months", "महीने", "مہینے"), 1, 120, 12)
        pool = int(members * each * span)
        st.markdown(L(f"Together you will have **{ui.rupees(pool)}** in {span} months, before interest from internal lending.",
                      f"{span} महीनों में आपके पास मिलकर **{ui.rupees(pool)}** होंगे, आपसी उधार के ब्याज से पहले।",
                      f"{span} مہینوں میں آپ کے پاس مل کر **{ui.rupees(pool)}** ہوں گے، آپسی ادھار کے سود سے پہلے۔"))
        st.link_button(L("DAY-NRLM official site", "DAY-NRLM आधिकारिक साइट", "DAY-NRLM سرکاری سائٹ"), "https://aajeevika.gov.in",
                       icon=":material/open_in_new:")
