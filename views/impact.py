import streamlit as st

from hausla import branding, content, services, ui

t, L = ui.t, ui.L
i = services.impact(ui.db())

ui.hero(t("nav_impact"),
        L("What Hausla has done so far, and how each part serves the UN Sustainable Development Goals.",
          "हौसला ने अब तक क्या किया, और हर हिस्सा संयुक्त राष्ट्र के सतत विकास लक्ष्यों को कैसे पूरा करता है।",
          "حوصلہ نے اب تک کیا کیا، اور ہر حصہ اقوامِ متحدہ کے پائیدار ترقی کے اہداف کو کیسے پورا کرتا ہے۔"))
ui.stats([(L("Members", "सदस्य", "اراکین"), i["members"]), (L("Verified mentors", "सत्यापित मेंटर", "تصدیق شدہ مینٹرز"), i["mentors"]),
          (L("Mentorships", "मेंटरशिप", "مینٹرشپ"), i["mentorships"]), (L("Women-led businesses", "महिला व्यवसाय", "خواتین کے کاروبار"), i["businesses"]),
          (L("Stories", "कहानियाँ", "کہانیاں"), i["stories"]), (L("Workplace ratings", "कार्यस्थल रेटिंग", "کام کی جگہ ریٹنگز"), i["reviews"]),
          (L("AI helps", "एआई मदद", "اے آئی مدد"), i["ai_helps"]), (L("Letters drafted", "पत्र तैयार", "خطوط تیار"), i["letters"]),
          (L("Helplines listed", "हेल्पलाइन", "ہیلپ لائنز"), len(content.helplines())),
          (L("Schemes listed", "योजनाएँ", "اسکیمیں"), len(content.schemes()))])

GOALS = {
    5: L("Rights guides, safety plans, digital safety, letters and complaints, verified mentors, and stories that build confidence.",
         "अधिकार गाइड, सुरक्षा योजनाएँ, डिजिटल सुरक्षा, पत्र और शिकायतें, सत्यापित मेंटर, और आत्मविश्वास बढ़ाने वाली कहानियाँ।",
         "حقوق کی گائیڈز، حفاظتی منصوبے، ڈیجیٹل حفاظت، خطوط اور شکایات، تصدیق شدہ مینٹرز، اور اعتماد بڑھانے والی کہانیاں۔"),
    8: L("Skills platforms, resume and interview coaching, maternity leave rights, a business directory, plans and loans for women.",
         "कौशल प्लेटफ़ॉर्म, रेज़्यूमे और इंटरव्यू कोचिंग, मातृत्व अवकाश अधिकार, व्यवसाय सूची, योजनाएँ और महिलाओं के लिए ऋण।",
         "ہنر کے پلیٹ فارم، ریزیومے اور انٹرویو کوچنگ، زچگی کی چھٹی کے حقوق، کاروباری فہرست، منصوبے اور خواتین کے لیے قرض۔"),
    10: L("Free, in three languages, for ages 13 to 100, with large text, read-aloud, the pay gap calculator and scheme finder.",
          "मुफ़्त, तीन भाषाओं में, 13 से 100 साल तक के लिए, बड़े अक्षर, पढ़कर सुनाने, वेतन अंतर कैलकुलेटर और योजना खोज के साथ।",
          "مفت، تین زبانوں میں، 13 سے 100 سال تک کے لیے، بڑے حروف، پڑھ کر سنانے، تنخواہ کے فرق کیلکولیٹر اور اسکیم تلاش کے ساتھ۔"),
    16: L("Helplines, police and court letters, free legal aid, anonymous workplace ratings and a moderated, safe community.",
          "हेल्पलाइन, पुलिस और अदालत के पत्र, मुफ़्त क़ानूनी मदद, गुमनाम कार्यस्थल रेटिंग और एक जाँचा-परखा, सुरक्षित समुदाय।",
          "ہیلپ لائنز، پولیس اور عدالت کے خطوط، مفت قانونی مدد، گمنام کام کی جگہ ریٹنگز اور ایک جانچی پرکھی، محفوظ برادری۔"),
}
for g, text in GOALS.items():
    info = branding.SDG[g]
    st.markdown(branding.card(f"SDG {g}: {info.get(ui.lang()) or info['en']}", text, color=info["color"]), unsafe_allow_html=True)
st.markdown(branding.sdg_badges(ui.lang()), unsafe_allow_html=True)
