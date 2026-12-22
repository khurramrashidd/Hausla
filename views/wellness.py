from datetime import date, timedelta

import streamlit as st

from hausla import components, content, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()

ui.hero(t("nav_wellness"),
        L("Plain, checked health information for every stage of life, a private period tracker, and where to get free care.",
          "जीवन के हर पड़ाव के लिए आसान, जाँची हुई स्वास्थ्य जानकारी, एक निजी माहवारी ट्रैकर, और मुफ़्त इलाज कहाँ मिले।",
          "زندگی کے ہر مرحلے کے لیے آسان، جانچی ہوئی صحت کی معلومات، ایک نجی ماہواری ٹریکر، اور مفت علاج کہاں ملے۔"))
st.caption(L("This is general information, not medical advice. See a doctor or visit your nearest government health centre for care.",
             "यह सामान्य जानकारी है, डॉक्टरी सलाह नहीं। इलाज के लिए डॉक्टर से मिलें या नज़दीकी सरकारी स्वास्थ्य केंद्र जाएँ।",
             "یہ عام معلومات ہے، طبی مشورہ نہیں۔ علاج کے لیے ڈاکٹر سے ملیں یا قریبی سرکاری صحت مرکز جائیں۔"))

rows = content.wellness_for(band)
show_tracker = band != "60+"
tabs = st.tabs([tr(w["title"]) for w in rows] + ([L("Period tracker", "माहवारी ट्रैकर", "ماہواری ٹریکر")] if show_tracker else []))
for tab, w in zip(tabs, rows, strict=False):
    with tab:
        ui.steps(w["points"], numbered=False)
        if w["id"] == "mind":
            ui.helplines(["14416"])
        ui.read_aloud("\n".join(tr(p) for p in w["points"]), key=f"ra_w_{w['id']}")

if show_tracker:
    with tabs[-1]:
        st.caption(L("Dates stay only in this browser on this device. Hausla never sees them.",
                     "तारीख़ें सिर्फ़ इसी डिवाइस के इस ब्राउज़र में रहती हैं। हौसला इन्हें कभी नहीं देखता।",
                     "تاریخیں صرف اسی ڈیوائس کے اس براؤزر میں رہتی ہیں۔ حوصلہ انہیں کبھی نہیں دیکھتا۔"))
        data, _ = components.device_data("periods", {"starts": []})
        starts = sorted({d for d in data.get("starts", []) if isinstance(d, str)})[-24:]
        with st.form("period", clear_on_submit=True):
            day = st.date_input(L("Day your period started", "माहवारी शुरू होने का दिन", "ماہواری شروع ہونے کا دن"), value=date.today(),
                                max_value=date.today())
            c1, c2 = st.columns(2)
            add = c1.form_submit_button(L("Add", "जोड़ें", "شامل کریں"), type="primary", icon=":material/add:")
            clear = c2.form_submit_button(L("Forget all dates", "सारी तारीख़ें भूल जाएँ", "ساری تاریخیں بھول جائیں"), icon=":material/delete:")
        if add:
            starts = sorted(set(starts) | {day.isoformat()})[-24:]
            components.device_save("periods", {"starts": starts})
            st.rerun()
        if clear:
            components.device_save("periods", None)
            st.rerun()
        days = [date.fromisoformat(d) for d in starts]
        gaps = [(b - a).days for a, b in zip(days, days[1:], strict=False) if 15 <= (b - a).days <= 60]
        if days:
            avg = round(sum(gaps) / len(gaps)) if gaps else 28
            nxt = days[-1] + timedelta(days=avg)
            ui.stats([(L("Last started", "पिछली शुरुआत", "پچھلی شروعات"), days[-1].strftime("%d %b")),
                      (L("Average cycle", "औसत चक्र", "اوسط چکر"), L(f"{avg} days", f"{avg} दिन", f"{avg} دن")),
                      (L("Next expected", "अगली संभावित", "اگلی متوقع"), nxt.strftime("%d %b"))])
            if gaps and (min(gaps) < 21 or max(gaps) > 35):
                st.info(L("Some of your cycles are shorter than 21 or longer than 35 days. That can be normal in the first years, but "
                          "if it keeps happening, see a doctor.",
                          "आपके कुछ चक्र 21 दिन से छोटे या 35 दिन से लंबे हैं। शुरुआती सालों में यह सामान्य हो सकता है, पर बार-बार हो तो डॉक्टर से मिलें।",
                          "آپ کے کچھ چکر 21 دن سے چھوٹے یا 35 دن سے لمبے ہیں۔ شروع کے سالوں میں یہ معمول ہو سکتا ہے، لیکن بار بار ہو تو ڈاکٹر سے ملیں۔"))
            st.caption(", ".join(d.strftime("%d %b %Y") for d in reversed(days[-6:])))
        else:
            st.caption(L("Add two or more start dates to see your cycle.", "अपना चक्र देखने के लिए दो या ज़्यादा तारीख़ें जोड़ें।",
                         "اپنا چکر دیکھنے کے لیے دو یا زیادہ تاریخیں شامل کریں۔"))

st.markdown(f"#### {L('Free care', 'मुफ़्त इलाज', 'مفت علاج')}")
ui.steps([L("Ayushman Bharat PM-JAY covers hospital care up to ₹5 lakh a year per family; everyone aged 70 and over is covered.",
            "आयुष्मान भारत PM-JAY हर परिवार को सालाना ₹5 लाख तक अस्पताल इलाज देता है; 70 साल और उससे ज़्यादा उम्र के सभी लोग शामिल हैं।",
            "آیوشمان بھارت PM-JAY ہر خاندان کو سالانہ ₹5 لاکھ تک ہسپتال علاج دیتا ہے؛ 70 سال اور اس سے زیادہ عمر کے سب لوگ شامل ہیں۔"),
          L("Government health centres give free check-ups, iron tablets, pregnancy care and medicines.",
            "सरकारी स्वास्थ्य केंद्र मुफ़्त जाँच, आयरन की गोलियाँ, गर्भावस्था देखभाल और दवाइयाँ देते हैं।",
            "سرکاری صحت مراکز مفت جانچ، آئرن کی گولیاں، حمل کی دیکھ بھال اور دوائیں دیتے ہیں۔"),
          L("Feeling low, anxious or alone? Tele-MANAS 14416 is free, private and open day and night.",
            "उदास, घबराहट या अकेलापन लग रहा है? टेली-मानस 14416 मुफ़्त, निजी और दिन-रात खुला है।",
            "اداس، گھبراہٹ یا اکیلا پن محسوس ہو رہا ہے؟ ٹیلی مانس 14416 مفت، نجی اور دن رات کھلا ہے۔")], numbered=False)
