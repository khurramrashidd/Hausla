import streamlit as st

from hausla import content, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
g = content.guides()

ui.hero(t("nav_digital"),
        L("Threats to share photos, fake or morphed images, stalking, hacked accounts, fraud and bullying: step-by-step help, "
          "and a privacy checkup for your phone.",
          "तस्वीरें फैलाने की धमकी, नक़ली या बदली तस्वीरें, पीछा करना, हैक हुए अकाउंट, धोखाधड़ी और बुलिंग: क़दम-दर-क़दम मदद, "
          "और आपके फ़ोन के लिए निजता जाँच।",
          "تصاویر پھیلانے کی دھمکی، جعلی یا بدلی تصاویر، پیچھا کرنا، ہیک ہوئے اکاؤنٹ، دھوکہ دہی اور بُلنگ: قدم بہ قدم مدد، "
          "اور آپ کے فون کے لیے پرائیویسی جانچ۔"))
ui.safe_note(L("It is not your fault.", "यह आपकी ग़लती नहीं है।", "یہ آپ کی غلطی نہیں۔"),
             L("Platforms must take down intimate or morphed images within hours of a complaint. Report at cybercrime.gov.in or "
               "call 1930.",
               "शिकायत के कुछ घंटों के भीतर प्लेटफ़ॉर्म को निजी या बदली हुई तस्वीरें हटानी होती हैं। cybercrime.gov.in पर शिकायत करें या 1930 पर कॉल करें।",
               "شکایت کے چند گھنٹوں کے اندر پلیٹ فارم کو نجی یا بدلی ہوئی تصاویر ہٹانی ہوتی ہیں۔ cybercrime.gov.in پر شکایت کریں یا 1930 پر کال کریں۔"))
ui.helplines(["1930", "112"] + (["1098"] if band == "13-17" else ["14490"]))

tabs = st.tabs([L("Get help", "मदद पाएँ", "مدد پائیں"), L("Privacy checkup", "निजता जाँच", "پرائیویسی جانچ")])
with tabs[0]:
    for item in content.digital_for(band):
        with st.expander(tr(item["title"]), icon=f":material/{item['icon']}:"):
            ui.steps(item["steps"])
    c1, c2 = st.columns(2)
    c1.link_button(L("Report at cybercrime.gov.in", "cybercrime.gov.in पर शिकायत", "cybercrime.gov.in پر شکایت"),
                   "https://cybercrime.gov.in", icon=":material/open_in_new:", width="stretch")
    c2.link_button(L("Stop an intimate image spreading (StopNCII)", "निजी तस्वीर फैलने से रोकें (StopNCII)",
                     "نجی تصویر پھیلنے سے روکیں (StopNCII)"), "https://stopncii.org", icon=":material/open_in_new:", width="stretch")
    st.caption(L("StopNCII makes a digital fingerprint of the image on your own phone, so the photo itself never leaves your "
                 "device. It is for adults; for anyone under 18, use cybercrime.gov.in or call 1098.",
                 "StopNCII आपके अपने फ़ोन पर तस्वीर की डिजिटल पहचान बनाता है, इसलिए तस्वीर आपके फ़ोन से बाहर नहीं जाती। यह वयस्कों के लिए है; "
                 "18 से कम उम्र के लिए cybercrime.gov.in इस्तेमाल करें या 1098 पर कॉल करें।",
                 "StopNCII آپ کے اپنے فون پر تصویر کی ڈیجیٹل شناخت بناتا ہے، اس لیے تصویر آپ کے فون سے باہر نہیں جاتی۔ یہ بالغوں کے لیے ہے؛ "
                 "18 سے کم عمر کے لیے cybercrime.gov.in استعمال کریں یا 1098 پر کال کریں۔"))

with tabs[1]:
    st.markdown(L("Tick what you have already done. Nothing here is saved.", "जो आप कर चुकी हैं उस पर निशान लगाएँ। यहाँ कुछ भी सहेजा नहीं जाता।",
                  "جو آپ کر چکی ہیں اس پر نشان لگائیں۔ یہاں کچھ بھی محفوظ نہیں ہوتا۔"))
    done = sum(st.checkbox(tr(x), key=f"pv_{i}") for i, x in enumerate(g["privacy"]))
    total = len(g["privacy"])
    st.progress(done / total, text=L(f"{done} of {total} done", f"{total} में से {done} पूरे", f"{total} میں سے {done} مکمل"))
    if done == total:
        st.success(L("Well done. Your accounts are much safer now.", "शाबाश। अब आपके अकाउंट कहीं ज़्यादा सुरक्षित हैं।",
                     "شاباش۔ اب آپ کے اکاؤنٹ کہیں زیادہ محفوظ ہیں۔"))
