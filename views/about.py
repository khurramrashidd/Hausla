import streamlit as st

from hausla import APP_FULL, APP_VERSION, AUTHOR, COMPANY, REPO_URL, SISTER_APPS, branding, content, ui
from hausla.mcp_server import TOOLS

t, L = ui.t, ui.L

ui.hero(t("nav_about"),
        L(f"{APP_FULL} is a free product of {COMPANY['name']}: {COMPANY['tagline']}.",
          f"{APP_FULL} {COMPANY['name']} का एक मुफ़्त उत्पाद है: {COMPANY['tagline']}।",
          f"{APP_FULL} {COMPANY['name']} کی ایک مفت پیشکش ہے: {COMPANY['tagline']}۔"))

st.markdown(f"#### {L('How Hausla keeps you safe', 'हौसला आपको सुरक्षित कैसे रखता है', 'حوصلہ آپ کو محفوظ کیسے رکھتا ہے')}")
ui.steps([
    L("Reading needs no account. Safety pages, AI questions and letters are never stored.",
      "पढ़ने के लिए अकाउंट नहीं चाहिए। सुरक्षा पेज, एआई सवाल और पत्र कभी सहेजे नहीं जाते।",
      "پڑھنے کے لیے اکاؤنٹ نہیں چاہیے۔ حفاظتی صفحات، اے آئی سوال اور خطوط کبھی محفوظ نہیں ہوتے۔"),
    L("The red Quick exit button replaces this page with a weather search in one tap.",
      "लाल 'तुरंत बाहर' बटन एक टैप में इस पेज की जगह मौसम की खोज खोल देता है।",
      "سرخ 'فوراً باہر' بٹن ایک ٹیپ میں اس صفحے کی جگہ موسم کی تلاش کھول دیتا ہے۔"),
    L("Girls aged 13 to 17 only see mentors who agreed to mentor teens, need a guardian's yes, cannot share contact details, "
      "and post stories without a name.",
      "13 से 17 साल की लड़कियों को सिर्फ़ वे मेंटर दिखती हैं जिन्होंने किशोरों की हामी दी है, अभिभावक की हाँ ज़रूरी है, संपर्क जानकारी साझा नहीं "
      "हो सकती, और कहानियाँ बिना नाम के जाती हैं।",
      "13 سے 17 سال کی لڑکیوں کو صرف وہ مینٹرز نظر آتی ہیں جنہوں نے نوعمروں کی حامی بھری ہے، سرپرست کی ہاں ضروری ہے، رابطے کی تفصیل شیئر نہیں "
      "ہو سکتی، اور کہانیاں بغیر نام کے جاتی ہیں۔"),
    L("Mentors and business listings are checked before they appear; stories and comments are moderated; anything reported by "
      "three people is hidden until checked.",
      "मेंटर और व्यवसाय सूची दिखने से पहले जाँची जाती हैं; कहानियाँ और टिप्पणियाँ जाँची जाती हैं; जिस चीज़ की तीन लोग रिपोर्ट करें, वह जाँच तक छुप जाती है।",
      "مینٹرز اور کاروباری فہرستیں نظر آنے سے پہلے جانچی جاتی ہیں؛ کہانیاں اور تبصرے جانچے جاتے ہیں؛ جس چیز کی تین لوگ رپورٹ کریں، وہ جانچ تک چھپ جاتی ہے۔"),
    L("If anything you write suggests you may hurt yourself, Hausla shows Tele-MANAS 14416 and 112 at once, instead of an AI reply.",
      "अगर आपके लिखे से लगे कि आप ख़ुद को नुक़सान पहुँचा सकती हैं, तो हौसला एआई जवाब की जगह तुरंत टेली-मानस 14416 और 112 दिखाता है।",
      "اگر آپ کے لکھے سے لگے کہ آپ خود کو نقصان پہنچا سکتی ہیں، تو حوصلہ اے آئی جواب کی جگہ فوراً ٹیلی مانس 14416 اور 112 دکھاتا ہے۔"),
    L("You can download or delete everything you posted from My account.", "'मेरा अकाउंट' से आप अपना पोस्ट किया सब कुछ डाउनलोड या मिटा सकती हैं।",
      "'میرا اکاؤنٹ' سے آپ اپنا پوسٹ کیا سب کچھ ڈاؤن لوڈ یا مٹا سکتی ہیں۔"),
], numbered=False)

st.markdown(f"#### {L('The SDGs Hausla serves', 'हौसला किन SDG के लिए काम करता है', 'حوصلہ کن SDGs کے لیے کام کرتا ہے')}")
st.markdown(branding.sdg_badges(ui.lang()), unsafe_allow_html=True)
st.page_link(ui.PAGES["impact"], label=t("nav_impact"), icon=":material/insights:")

st.markdown(f"#### {L('Facts and sources', 'तथ्य और स्रोत', 'حقائق اور ماخذ')}")
st.markdown(L(f"Helplines, laws, schemes and pay data were checked against official government sources on {content.checked()}. "
              "Each guide and scheme links to its official page; please confirm there before you act.",
              f"हेल्पलाइन, क़ानून, योजनाएँ और वेतन आँकड़े {content.checked()} को आधिकारिक सरकारी स्रोतों से जाँचे गए। हर गाइड और योजना अपने आधिकारिक "
              "पेज से जुड़ी है; कुछ करने से पहले वहाँ पुष्टि करें।",
              f"ہیلپ لائنز، قوانین، اسکیمیں اور تنخواہ کے اعداد و شمار {content.checked()} کو سرکاری ذرائع سے جانچے گئے۔ ہر گائیڈ اور اسکیم اپنے سرکاری "
              "صفحے سے جڑی ہے؛ کچھ کرنے سے پہلے وہاں تصدیق کریں۔"))

st.markdown(f"#### {L('Sister apps by Ibtidaa Tech', 'इब्तिदा टेक के दूसरे ऐप', 'ابتداء ٹیک کی دوسری ایپس')}")
st.markdown(" · ".join(f"[{name}]({url})" for name, url in SISTER_APPS.items()))

with st.expander(L("For developers: MCP server", "डेवलपर्स के लिए: MCP सर्वर", "ڈیولپرز کے لیے: MCP سرور")):
    st.markdown(L("Hausla's tools are also an MCP server for Claude Desktop, VS Code or Cursor:", "हौसला के टूल Claude Desktop, VS Code या Cursor के लिए "
                  "MCP सर्वर भी हैं:", "حوصلہ کے ٹولز Claude Desktop، VS Code یا Cursor کے لیے MCP سرور بھی ہیں:"))
    st.code("python mcp_server.py          # stdio\npython mcp_server.py --http   # http://127.0.0.1:8000/mcp", language="bash")
    st.markdown(", ".join(f"`{x}`" for x in TOOLS))
    st.markdown(f"[{REPO_URL}]({REPO_URL})")

st.caption(f"{APP_FULL} v{APP_VERSION} · {COMPANY['name']} · " + L("Built by", "निर्माता", "تیار کنندہ") + f" [{AUTHOR['name']}]({AUTHOR['linkedin']})")
