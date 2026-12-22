import streamlit as st

from hausla import ai, pdf, services, ui

t, L = ui.t, ui.L
band = ui.band()

KINDS = {
    "police": L("Police: request to register an FIR (Zero FIR at any station)", "पुलिस: FIR दर्ज करने का अनुरोध (किसी भी थाने में ज़ीरो FIR)",
                "پولیس: FIR درج کرنے کی درخواست (کسی بھی تھانے میں زیرو FIR)"),
    "cyber": L("Cyber crime: online threats or misuse of my photos", "साइबर अपराध: ऑनलाइन धमकी या मेरी तस्वीरों का ग़लत इस्तेमाल",
               "سائبر جرم: آن لائن دھمکی یا میری تصاویر کا غلط استعمال"),
    "posh": L("Workplace sexual harassment (POSH Internal Committee)", "कार्यस्थल पर यौन उत्पीड़न (POSH आंतरिक समिति)",
              "کام کی جگہ پر جنسی ہراسانی (POSH اندرونی کمیٹی)"),
    "dv": L("Domestic violence: letter to the Protection Officer", "घरेलू हिंसा: संरक्षण अधिकारी को पत्र", "گھریلو تشدد: پروٹیکشن آفیسر کو خط"),
    "maintenance": L("Maintenance from husband (BNSS section 144)", "पति से भरण-पोषण (BNSS धारा 144)", "شوہر سے نان نفقہ (BNSS دفعہ 144)"),
    "pay": L("Unequal pay: request for review", "असमान वेतन: समीक्षा का अनुरोध", "غیر مساوی تنخواہ: جائزے کی درخواست"),
    "leave": L("Maternity leave notice to employer", "नियोक्ता को मातृत्व अवकाश की सूचना", "آجر کو زچگی کی چھٹی کی اطلاع"),
    "rti": L("RTI: ask a government office for information", "RTI: सरकारी दफ़्तर से जानकारी माँगें", "RTI: سرکاری دفتر سے معلومات مانگیں"),
}
NEEDS_ORG = {"posh", "pay", "leave", "rti"}
ADULT = {"posh", "dv", "maintenance", "pay", "leave"}

ui.hero(t("nav_letters"),
        L("Fill in what happened and get a clear, formal letter you can print, sign and hand in. Hausla does not keep what you "
          "type: download your letter before you leave.",
          "जो हुआ वह भरें और साफ़, औपचारिक पत्र पाएँ जिसे आप प्रिंट करके, हस्ताक्षर करके जमा कर सकें। आप जो लिखती हैं, हौसला उसे नहीं रखता: "
          "जाने से पहले अपना पत्र डाउनलोड कर लें।",
          "جو ہوا وہ بھریں اور صاف، رسمی خط پائیں جسے آپ پرنٹ کرکے، دستخط کرکے جمع کر سکیں۔ آپ جو لکھتی ہیں، حوصلہ اسے نہیں رکھتا: "
          "جانے سے پہلے اپنا خط ڈاؤن لوڈ کر لیں۔"))

kinds = [k for k in KINDS if not (band == "13-17" and k in ADULT)]
kind = st.selectbox(L("What do you need to write?", "आपको क्या लिखना है?", "آپ کو کیا لکھنا ہے؟"), kinds, format_func=KINDS.get)
if band == "13-17":
    ui.note(L("Please involve a parent, teacher or another adult you trust. CHILDLINE 1098 can also help you file a complaint.",
              "कृपया किसी माता-पिता, शिक्षक या किसी भरोसेमंद बड़े को साथ लें। चाइल्डलाइन 1098 भी शिकायत दर्ज करने में मदद कर सकती है।",
              "براہِ کرم والدین، استاد یا کسی بھروسے والے بڑے کو ساتھ لیں۔ چائلڈ لائن 1098 بھی شکایت درج کرنے میں مدد کر سکتی ہے۔"))

with st.form("letter"):
    c1, c2 = st.columns(2)
    name = c1.text_input(L("Your name", "आपका नाम", "آپ کا نام"), max_chars=60)
    place = c2.text_input(L("Town or city", "क़स्बा या शहर", "قصبہ یا شہر"), max_chars=60)
    address = st.text_input(L("Your address (optional)", "आपका पता (वैकल्पिक)", "آپ کا پتہ (اختیاری)"), max_chars=200)
    org = st.text_input(L("Company or office name", "कंपनी या दफ़्तर का नाम", "کمپنی یا دفتر کا نام"), max_chars=100) \
        if kind in NEEDS_ORG else ""
    when = st.text_input(L("When did it happen? (dates)", "यह कब हुआ? (तारीख़ें)", "یہ کب ہوا؟ (تاریخیں)"), max_chars=100)
    facts = st.text_area(L("What happened? Say who, what, where and when. Mention any proof you have.",
                           "क्या हुआ? कौन, क्या, कहाँ और कब बताएँ। आपके पास जो सबूत है उसका ज़िक्र करें।",
                           "کیا ہوا؟ کون، کیا، کہاں اور کب بتائیں۔ آپ کے پاس جو ثبوت ہے اس کا ذکر کریں۔"), height=160, max_chars=3000)
    phone = st.text_input(L("Phone to write on the letter (optional, not saved)", "पत्र पर लिखने के लिए फ़ोन (वैकल्पिक, सहेजा नहीं जाता)",
                            "خط پر لکھنے کے لیے فون (اختیاری، محفوظ نہیں ہوتا)"), max_chars=20)
    use_ai = st.toggle(L("Polish the wording with AI", "एआई से भाषा सुधारें", "اے آئی سے زبان بہتر کریں"), value=True)
    go = st.form_submit_button(L("Write my letter", "मेरा पत्र लिखें", "میرا خط لکھیں"), type="primary", icon=":material/edit:")

if go:
    details = {"name": name, "place": place, "address": address, "org": org, "when": when, "facts": facts, "phone": phone}
    try:
        with st.spinner(t("thinking")):
            ans = ai.draft_letter(kind, details, ui.lang(), band, allow_cloud=ui.ai_gate() if use_ai else False)
        services.bump(ui.db(), "letters")
        st.session_state.letter_out = {"kind": kind, "ans": ans}
    except services.Problem as exc:
        ui.problem(exc)

saved = st.session_state.get("letter_out")
if saved and saved["kind"] == kind:
    ans = saved["ans"]
    if ans.crisis:
        ui.show_answer(ans, key="letter")
    else:
        text = st.text_area(L("Your letter (you can edit it)", "आपका पत्र (आप इसे बदल सकती हैं)", "آپ کا خط (آپ اسے بدل سکتی ہیں)"),
                            ans.text, height=420, key=f"letter_text_{kind}")
        ui.ai_note(ans)
        c1, c2 = st.columns(2)
        c1.download_button(L("Download PDF", "PDF डाउनलोड करें", "PDF ڈاؤن لوڈ کریں"),
                           pdf.document(ai.LETTER_SUBJECT[kind], text), file_name=f"hausla-{kind}-letter.pdf",
                           mime="application/pdf", icon=":material/picture_as_pdf:", width="stretch")
        c2.download_button(L("Download text", "टेक्स्ट डाउनलोड करें", "ٹیکسٹ ڈاؤن لوڈ کریں"), text,
                           file_name=f"hausla-{kind}-letter.txt", icon=":material/download:", width="stretch")
        ui.note(L("Before you hand it in: read it fully, fill every [bracket], sign it, keep a copy, and ask for a stamped "
                  "receipt or the FIR number. Free legal aid: call 15100.",
                  "जमा करने से पहले: पूरा पढ़ें, हर [कोष्ठक] भरें, हस्ताक्षर करें, एक कॉपी रखें, और मुहर लगी रसीद या FIR नंबर माँगें। "
                  "मुफ़्त क़ानूनी मदद: 15100 पर कॉल करें।",
                  "جمع کرنے سے پہلے: پورا پڑھیں، ہر [بریکٹ] بھریں، دستخط کریں، ایک کاپی رکھیں، اور مہر لگی رسید یا FIR نمبر مانگیں۔ "
                  "مفت قانونی مدد: 15100 پر کال کریں۔"))
st.caption(t("not_lawyer"))
