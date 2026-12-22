import streamlit as st

from hausla import content, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
g = content.guides()

ui.hero(t("nav_safety"),
        L("Help numbers, a safety plan, warning signs, how to help a friend, safe travel and self-defence. Nothing on this page is "
          "saved, and the red Quick exit button at the top opens a weather page at once.",
          "मदद के नंबर, सुरक्षा योजना, ख़तरे के संकेत, दोस्त की मदद कैसे करें, सुरक्षित यात्रा और आत्मरक्षा। इस पेज पर कुछ भी सहेजा नहीं "
          "जाता, और ऊपर का लाल 'तुरंत बाहर' बटन तुरंत मौसम का पेज खोल देता है।",
          "مدد کے نمبر، حفاظتی منصوبہ، خطرے کی نشانیاں، دوست کی مدد کیسے کریں، محفوظ سفر اور اپنا دفاع۔ اس صفحے پر کچھ بھی محفوظ نہیں "
          "ہوتا، اور اوپر کا سرخ 'فوراً باہر' بٹن فوراً موسم کا صفحہ کھول دیتا ہے۔"))
ui.quick_exit()

tabs = st.tabs([L("Help now", "अभी मदद", "ابھی مدد"), L("Safety plan", "सुरक्षा योजना", "حفاظتی منصوبہ"),
                L("Warning signs", "ख़तरे के संकेत", "خطرے کی نشانیاں"), L("Help a friend", "दोस्त की मदद", "دوست کی مدد"),
                L("Safe travel", "सुरक्षित यात्रा", "محفوظ سفر"), L("Self-defence", "आत्मरक्षा", "اپنا دفاع")])

with tabs[0]:
    st.markdown(L("Tap a number to call. All are free.", "कॉल करने के लिए नंबर पर टैप करें। सभी मुफ़्त हैं।",
                  "کال کرنے کے لیے نمبر پر ٹیپ کریں۔ سب مفت ہیں۔"))
    for h in content.helplines_for(band):
        with st.container(border=True):
            c1, c2 = st.columns([1, 4])
            c1.markdown(f"### [{h['number']}](tel:{h['tel']})")
            c2.markdown(f"**{tr(h['name'])}**  \n{tr(h['what'])}")
            c2.caption(L("Hours", "समय", "اوقات") + f": {h['hours']}")
    ui.note(L("If you cannot speak, the 112 India app has an SOS button, and on many phones pressing the power button three or "
              "five times sends an SOS. Set it up today, when you are safe.",
              "अगर आप बोल नहीं सकतीं, तो 112 इंडिया ऐप में SOS बटन है, और कई फ़ोनों में पावर बटन तीन या पाँच बार दबाने से SOS जाता है। "
              "आज ही, जब आप सुरक्षित हों, इसे सेट कर लें।",
              "اگر آپ بول نہیں سکتیں، تو 112 انڈیا ایپ میں SOS بٹن ہے، اور کئی فونز میں پاور بٹن تین یا پانچ بار دبانے سے SOS جاتا ہے۔ "
              "آج ہی، جب آپ محفوظ ہوں، اسے سیٹ کر لیں۔"))
    st.caption(t("checked_on", date=content.checked()))

with tabs[1]:
    st.markdown(L("A plan made on a calm day helps on a hard one. Keep it in your head, not on paper at home.",
                  "शांत दिन में बनाई योजना मुश्किल दिन में काम आती है। इसे घर पर काग़ज़ पर नहीं, अपने मन में रखें।",
                  "پرسکون دن میں بنایا منصوبہ مشکل دن میں کام آتا ہے۔ اسے گھر پر کاغذ پر نہیں، اپنے ذہن میں رکھیں۔"))
    ui.steps(g["safety_plan"])
    ui.read_aloud("\n".join(tr(x) for x in g["safety_plan"]), key="ra_plan")
    st.page_link(ui.PAGES["rights"], label=L("Your rights against violence at home", "घरेलू हिंसा के ख़िलाफ़ आपके अधिकार",
                                             "گھریلو تشدد کے خلاف آپ کے حقوق"), icon=":material/balance:")

with tabs[2]:
    st.markdown(L("Abuse is not only hitting. If someone in your life does these things again and again, it is not your fault, "
                  "and help is there.",
                  "दुर्व्यवहार सिर्फ़ मारना नहीं है। अगर आपकी ज़िंदगी में कोई बार-बार ये बातें करता है, तो यह आपकी ग़लती नहीं है, और मदद मौजूद है।",
                  "بدسلوکی صرف مارنا نہیں۔ اگر آپ کی زندگی میں کوئی بار بار یہ باتیں کرتا ہے، تو یہ آپ کی غلطی نہیں، اور مدد موجود ہے۔"))
    ui.steps(g["signs"], numbered=False)
    ui.helplines(["181", "112"] + (["1098"] if band == "13-17" else ["14490"]))

with tabs[3]:
    ui.steps(g["help_friend"])

with tabs[4]:
    ui.steps(g["travel"])
    ui.note(L("On trains, call 139 for railway help. Many cities have women-only coaches and pink buses or autos.",
              "ट्रेन में रेलवे मदद के लिए 139 पर कॉल करें। कई शहरों में सिर्फ़ महिलाओं के डिब्बे और पिंक बसें या ऑटो हैं।",
              "ٹرین میں ریلوے مدد کے لیے 139 پر کال کریں۔ کئی شہروں میں صرف خواتین کے ڈبے اور پنک بسیں یا آٹو ہیں۔"))

with tabs[5]:
    ui.steps(g["self_defence"])
    st.caption(L("Many state police forces run free self-defence camps for women and schoolgirls. Ask at your nearest police "
                 "station or your school.",
                 "कई राज्यों की पुलिस महिलाओं और स्कूली लड़कियों के लिए मुफ़्त आत्मरक्षा शिविर चलाती है। नज़दीकी थाने या अपने स्कूल में पूछें।",
                 "کئی ریاستوں کی پولیس خواتین اور اسکولی لڑکیوں کے لیے مفت اپنے دفاع کے کیمپ چلاتی ہے۔ قریبی تھانے یا اپنے اسکول میں پوچھیں۔"))
