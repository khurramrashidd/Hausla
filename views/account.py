import json

import streamlit as st

from hausla import components, services, ui

t, L = ui.t, ui.L
db = ui.db()

ui.hero(t("nav_account"),
        L("Your profile, what Hausla keeps about you, and how to delete it.", "आपकी प्रोफ़ाइल, हौसला आपके बारे में क्या रखता है, और उसे कैसे मिटाएँ।",
          "آپ کی پروفائل، حوصلہ آپ کے بارے میں کیا رکھتا ہے، اور اسے کیسے مٹائیں۔"))

p = ui.need_profile()
if p:
    ui.profile_form(p)
    st.divider()
    st.markdown(f"#### {L('What Hausla keeps', 'हौसला क्या रखता है', 'حوصلہ کیا رکھتا ہے')}")
    ui.steps([L("Your display name, age group and city. Not your email: you are stored under a scrambled code made from it.",
                "आपका दिखने वाला नाम, उम्र वर्ग और शहर। आपका ईमेल नहीं: आप उससे बने एक बदले हुए कोड के नाम से रखी जाती हैं।",
                "آپ کا دکھنے والا نام، عمر کا گروپ اور شہر۔ آپ کا ای میل نہیں: آپ اس سے بنے ایک بدلے ہوئے کوڈ کے نام سے رکھی جاتی ہیں۔"),
              L("What you choose to post: mentor profile, requests and messages, listings, stories, ratings, reports and feedback.",
                "जो आप ख़ुद पोस्ट करती हैं: मेंटर प्रोफ़ाइल, अनुरोध और संदेश, सूचियाँ, कहानियाँ, रेटिंग, रिपोर्ट और राय।",
                "جو آپ خود پوسٹ کرتی ہیں: مینٹر پروفائل، درخواستیں اور پیغامات، فہرستیں، کہانیاں، ریٹنگز، رپورٹس اور رائے۔"),
              L("Never: your questions to the AI, letters, budgets, period dates or anything on the safety pages.",
                "कभी नहीं: एआई से आपके सवाल, पत्र, बजट, माहवारी की तारीख़ें या सुरक्षा पेजों की कोई चीज़।",
                "کبھی نہیں: اے آئی سے آپ کے سوال، خطوط، بجٹ، ماہواری کی تاریخیں یا حفاظتی صفحات کی کوئی چیز۔")], numbered=False)

    mine = {"profile": p, "mentor": db.get("mentors", ui.uid()), "mentorships": services.my_mentorships(db, ui.uid()),
            "businesses": db.where("businesses", uid=ui.uid()), "stories": db.where("stories", uid=ui.uid()),
            "reviews": db.where("reviews", owner=ui.uid())}
    st.download_button(L("Download my data", "मेरा डेटा डाउनलोड करें", "میرا ڈیٹا ڈاؤن لوڈ کریں"),
                       json.dumps(mine, ensure_ascii=False, indent=2, default=str), file_name="hausla-my-data.json",
                       mime="application/json", icon=":material/download:")

    st.markdown(f"#### {L('Delete everything', 'सब कुछ मिटाएँ', 'سب کچھ مٹائیں')}")
    sure = st.checkbox(L("I understand this removes my profile and everything I posted, and cannot be undone.",
                         "मैं समझती हूँ कि इससे मेरी प्रोफ़ाइल और मेरा पोस्ट किया सब कुछ हट जाएगा, और यह वापस नहीं होगा।",
                         "میں سمجھتی ہوں کہ اس سے میری پروفائل اور میرا پوسٹ کیا سب کچھ ہٹ جائے گا، اور یہ واپس نہیں ہوگا۔"))
    if st.button(L("Delete my data", "मेरा डेटा मिटाएँ", "میرا ڈیٹا مٹائیں"), type="primary", disabled=not sure, icon=":material/delete_forever:"):
        n = services.delete_my_data(db, ui.uid())
        for name in ("budget", "goal", "periods"):
            components.device_save(name, None)
        st.success(L(f"Deleted {n} records.", f"{n} रिकॉर्ड मिटाए गए।", f"{n} ریکارڈ مٹائے گئے۔"))
        ui.logout()
