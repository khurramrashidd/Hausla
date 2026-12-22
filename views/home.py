from datetime import date

import streamlit as st

from hausla import branding, content, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()

ui.hero(L("Hausla means courage. Rise with it.", "हौसला यानी हिम्मत। इसके साथ आगे बढ़ें।", "حوصلہ یعنی ہمت۔ اس کے ساتھ آگے بڑھیں۔"),
        L("Free help for every woman and girl in India, from 13 to 100: safety, your rights, government schemes, jobs, money, "
          "your own business, verified mentors and a caring community. In English, Hindi and Urdu.",
          "भारत की हर महिला और लड़की के लिए मुफ़्त मदद, 13 से 100 साल तक: सुरक्षा, आपके अधिकार, सरकारी योजनाएँ, नौकरी, पैसा, "
          "अपना व्यवसाय, सत्यापित मेंटर और एक साथ देने वाला समुदाय। अंग्रेज़ी, हिंदी और उर्दू में।",
          "بھارت کی ہر عورت اور لڑکی کے لیے مفت مدد، 13 سے 100 سال تک: حفاظت، آپ کے حقوق، سرکاری اسکیمیں، نوکری، پیسہ، "
          "اپنا کاروبار، تصدیق شدہ مینٹرز اور ساتھ دینے والی برادری۔ انگریزی، ہندی اور اردو میں۔"))

ui.safe_note(L("In danger right now?", "क्या अभी ख़तरा है?", "کیا ابھی خطرہ ہے؟"),
             L("Call 112. Tap a number below to call. Nothing you read on Hausla is saved.",
               "112 पर कॉल करें। कॉल करने के लिए नीचे किसी नंबर पर टैप करें। हौसला पर आप जो पढ़ती हैं, वह सहेजा नहीं जाता।",
               "112 پر کال کریں۔ کال کرنے کے لیے نیچے کسی نمبر پر ٹیپ کریں۔ حوصلہ پر آپ جو پڑھتی ہیں، وہ محفوظ نہیں ہوتا۔"))
ui.helplines(content.helplines_for(band)[:5])

if band == "13-17":
    ui.note(L("You are in the teens section. Content here is made for girls aged 13 to 17. Mentors you can talk to have agreed to "
              "mentor teens, and a parent or guardian must say yes first. CHILDLINE 1098 is free, day and night.",
              "आप किशोर हिस्से में हैं। यहाँ की सामग्री 13 से 17 साल की लड़कियों के लिए बनी है। जिन मेंटरों से आप बात कर सकती हैं, "
              "उन्होंने किशोरों को मेंटर करने की हामी दी है, और पहले माता-पिता या अभिभावक की हाँ ज़रूरी है। चाइल्डलाइन 1098 दिन-रात मुफ़्त है।",
              "آپ نوعمر حصے میں ہیں۔ یہاں کا مواد 13 سے 17 سال کی لڑکیوں کے لیے بنا ہے۔ جن مینٹرز سے آپ بات کر سکتی ہیں، "
              "انہوں نے نوعمروں کو مینٹر کرنے کی حامی بھری ہے، اور پہلے والدین یا سرپرست کی ہاں ضروری ہے۔ چائلڈ لائن 1098 دن رات مفت ہے۔"))
elif band == "60+":
    ui.note(L("Welcome. Use the text size buttons on the left to make the words bigger. Elderline 14567 helps older people "
              "with pension, legal and health questions, 8 am to 8 pm.",
              "स्वागत है। शब्द बड़े करने के लिए बाईं ओर के अक्षर आकार बटन इस्तेमाल करें। एल्डरलाइन 14567 बुज़ुर्गों को पेंशन, क़ानूनी और "
              "स्वास्थ्य सवालों में सुबह 8 से रात 8 बजे तक मदद करती है।",
              "خوش آمدید۔ الفاظ بڑے کرنے کے لیے بائیں طرف کے حروف کے سائز کے بٹن استعمال کریں۔ ایلڈر لائن 14567 بزرگوں کو پنشن، قانونی "
              "اور صحت کے سوالوں میں صبح 8 سے رات 8 بجے تک مدد کرتی ہے۔"))

st.markdown(f"### {L('What do you need today?', 'आज आपको क्या चाहिए?', 'آج آپ کو کیا چاہیے؟')}")
tiles = [
    ("safety", "emergency", L("Feel safe at home, outside and on the move", "घर, बाहर और सफ़र में सुरक्षित रहें", "گھر، باہر اور سفر میں محفوظ رہیں")),
    ("rights", "balance", L("Know the law in plain words, and ask the AI", "क़ानून आसान शब्दों में जानें, और एआई से पूछें", "قانون آسان الفاظ میں جانیں، اور اے آئی سے پوچھیں")),
    ("letters", "edit_document", L("Write an FIR request, POSH or other complaint", "FIR अनुरोध, POSH या दूसरी शिकायत लिखें", "FIR درخواست، POSH یا دوسری شکایت لکھیں")),
    ("digital", "phonelink_lock", L("Stop online threats, deepfakes and fraud", "ऑनलाइन धमकी, डीपफ़ेक और धोखाधड़ी रोकें", "آن لائن دھمکی، ڈیپ فیک اور دھوکہ دہی روکیں")),
    ("schemes", "redeem", L("Find government schemes made for you", "अपने लिए बनी सरकारी योजनाएँ खोजें", "اپنے لیے بنی سرکاری اسکیمیں تلاش کریں")),
    ("work", "work", L("Jobs, skills, resume, interviews, fair pay", "नौकरी, कौशल, रेज़्यूमे, इंटरव्यू, बराबर वेतन", "نوکری، ہنر، ریزیومے، انٹرویو، برابر تنخواہ")),
    ("money", "savings", L("Budget, save, avoid scams, start an SHG", "बजट, बचत, धोखे से बचें, SHG शुरू करें", "بجٹ، بچت، دھوکے سے بچیں، SHG شروع کریں")),
    ("business", "storefront", L("Start or grow your business", "अपना व्यवसाय शुरू करें या बढ़ाएँ", "اپنا کاروبار شروع کریں یا بڑھائیں")),
    ("mentors", "diversity_3", L("Talk to a verified woman mentor", "किसी सत्यापित महिला मेंटर से बात करें", "کسی تصدیق شدہ خاتون مینٹر سے بات کریں")),
    ("stories", "auto_stories", L("Read and share stories of courage", "हिम्मत की कहानियाँ पढ़ें और साझा करें", "ہمت کی کہانیاں پڑھیں اور شیئر کریں")),
    ("reviews", "reviews", L("Is this workplace safe and fair for women?", "क्या यह कार्यस्थल महिलाओं के लिए सुरक्षित और न्यायपूर्ण है?", "کیا یہ کام کی جگہ خواتین کے لیے محفوظ اور منصفانہ ہے؟")),
    ("wellness", "spa", L("Periods, pregnancy, mind and health", "माहवारी, गर्भावस्था, मन और सेहत", "ماہواری، حمل، ذہن اور صحت")),
]
cols = st.columns(3)
for i, (key, icon, text) in enumerate(tiles):
    with cols[i % 3], st.container(border=True):
        st.page_link(ui.PAGES[key], label=t(f"nav_{key}"), icon=f":material/{icon}:")
        st.caption(text)

leaders = content.guides()["leaders"]
w = leaders[date.today().toordinal() % len(leaders)]
st.markdown(f"### {L('Woman of the day', 'आज की प्रेरणा', 'آج کی مثال')}")
st.markdown(branding.card(w["name"], tr(w["what"])), unsafe_allow_html=True)

st.markdown(f"### {L('The goals Hausla works for', 'हौसला किन लक्ष्यों के लिए काम करता है', 'حوصلہ کن اہداف کے لیے کام کرتا ہے')}")
st.markdown(branding.sdg_badges(ui.lang()), unsafe_allow_html=True)
st.page_link(ui.PAGES["impact"], label=L("See how each goal is served", "देखें हर लक्ष्य कैसे पूरा होता है", "دیکھیں ہر ہدف کیسے پورا ہوتا ہے"),
             icon=":material/insights:")
