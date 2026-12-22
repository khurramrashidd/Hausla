import streamlit as st

from hausla import content, services, ui

t, L, tr = ui.t, ui.L, ui.tr

ui.hero(t("nav_schemes"),
        L("Tell Hausla about your life and see the government schemes that fit: savings for daughters, money in pregnancy, "
          "business loans, self-help groups, pensions, health cover, hostels and more.",
          "हौसला को अपनी ज़िंदगी के बारे में बताएँ और देखें कौन सी सरकारी योजनाएँ आप पर लागू होती हैं: बेटियों के लिए बचत, गर्भावस्था में "
          "पैसा, व्यवसाय ऋण, स्वयं सहायता समूह, पेंशन, स्वास्थ्य बीमा, हॉस्टल और भी बहुत कुछ।",
          "حوصلہ کو اپنی زندگی کے بارے میں بتائیں اور دیکھیں کون سی سرکاری اسکیمیں آپ پر لاگو ہوتی ہیں: بیٹیوں کے لیے بچت، حمل میں "
          "پیسہ، کاروباری قرض، سیلف ہیلپ گروپ، پنشن، صحت بیمہ، ہاسٹل اور بہت کچھ۔"))

sit = content.situations()
bands = list(services.AGE_BANDS)
c1, c2 = st.columns([1, 2])
mine = ui.band()
band = c1.selectbox(t("f_band"), bands, index=bands.index(mine) if mine in bands else 2, format_func=lambda b: t(f"band_{b}"))
chosen = c2.multiselect(L("Which of these fit you?", "इनमें से कौन सी बातें आप पर लागू होती हैं?", "ان میں سے کون سی باتیں آپ پر لاگو ہوتی ہیں؟"),
                        list(sit), format_func=lambda k: tr(sit[k]))
show_closed = st.toggle(L("Also show schemes that are closed or only announced", "बंद या सिर्फ़ घोषित योजनाएँ भी दिखाएँ",
                          "بند یا صرف اعلان شدہ اسکیمیں بھی دکھائیں"))
rows = content.find_schemes(band, chosen, include_closed=show_closed)
if not show_closed:
    rows = [r for r in rows if r["status"] == "open"]
st.markdown(f"**{L(f'{len(rows)} schemes', f'{len(rows)} योजनाएँ', f'{len(rows)} اسکیمیں')}**")

STATUS = {"open": L("Open", "चालू", "جاری"), "announced": L("Announced, not yet open", "घोषित, अभी शुरू नहीं", "اعلان شدہ، ابھی شروع نہیں"),
          "closed": L("Closed to new applicants", "नए आवेदकों के लिए बंद", "نئے درخواست دہندگان کے لیے بند")}
for s in rows:
    with st.container(border=True):
        st.markdown(f"**{tr(s['name'])}** " + ui.pill(STATUS[s["status"]], s["status"]), unsafe_allow_html=True)
        st.markdown(tr(s["benefit"]))
        st.markdown(f"**{L('Who can get it', 'कौन ले सकता है', 'کون لے سکتا ہے')}:** {tr(s['who'])}")
        st.markdown(f"**{L('How to apply', 'आवेदन कैसे करें', 'درخواست کیسے دیں')}:** {tr(s['how'])}")
        if s.get("rural"):
            st.caption(tr(s["rural"]))
        st.link_button(L("Official website", "आधिकारिक वेबसाइट", "سرکاری ویب سائٹ"), s["link"], icon=":material/open_in_new:")
if not rows:
    st.info(L("Nothing matched. Try fewer choices.", "कुछ नहीं मिला। कम विकल्प चुनकर देखें।", "کچھ نہیں ملا۔ کم انتخاب کر کے دیکھیں۔"))
ui.note(L("Never pay an agent to apply. Government schemes are free to apply for; beware of anyone who asks for money or an OTP.",
          "आवेदन के लिए किसी एजेंट को पैसे न दें। सरकारी योजनाओं में आवेदन मुफ़्त है; पैसे या OTP माँगने वाले से सावधान रहें।",
          "درخواست کے لیے کسی ایجنٹ کو پیسے نہ دیں۔ سرکاری اسکیموں میں درخواست مفت ہے؛ پیسے یا OTP مانگنے والے سے ہوشیار رہیں۔"))
st.caption(t("checked_on", date=content.checked()))
