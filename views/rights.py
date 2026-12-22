import streamlit as st

from hausla import ai, content, ui

t, L, tr = ui.t, ui.L, ui.tr
band = ui.band()
guides = content.rights_for(band)
ids = [g["id"] for g in guides]

ui.hero(t("nav_rights"),
        L("Your rights under Indian law in plain words: what the law says, what to do, who to call. Updated for the Bharatiya "
          "Nyaya Sanhita (which replaced the IPC in 2024) and the labour codes (in force since November 2025).",
          "भारतीय क़ानून में आपके अधिकार आसान शब्दों में: क़ानून क्या कहता है, क्या करें, किसे कॉल करें। भारतीय न्याय संहिता (जिसने 2024 में "
          "IPC की जगह ली) और श्रम संहिताओं (नवंबर 2025 से लागू) के अनुसार।",
          "بھارتی قانون میں آپ کے حقوق آسان الفاظ میں: قانون کیا کہتا ہے، کیا کریں، کسے کال کریں۔ بھارتیہ نیائے سنہتا (جس نے 2024 میں "
          "IPC کی جگہ لی) اور لیبر کوڈز (نومبر 2025 سے نافذ) کے مطابق۔"))

st.markdown(f"#### {L('Ask in your own words', 'अपने शब्दों में पूछें', 'اپنے الفاظ میں پوچھیں')}")
with st.form("ask_rights"):
    q = st.text_area(L("What is happening?", "क्या हो रहा है?", "کیا ہو رہا ہے؟"), max_chars=1200, height=110,
                     placeholder=L("For example: my in-laws keep asking for money and my husband hits me",
                                   "जैसे: मेरे ससुराल वाले पैसे माँगते रहते हैं और पति मारता है",
                                   "جیسے: میرے سسرال والے پیسے مانگتے رہتے ہیں اور شوہر مارتا ہے"))
    st.caption(t("not_saved"))
    asked = st.form_submit_button(L("Explain my rights", "मेरे अधिकार समझाएँ", "میرے حقوق سمجھائیں"), type="primary",
                                  icon=":material/balance:")
if asked and q.strip():
    with st.spinner(t("thinking")):
        ans = ai.rights_answer(q, ui.lang(), band, allow_cloud=ui.ai_gate())
    if ans.text:
        ui.show_answer(ans, key="rights")
    if ans.guides:
        st.session_state.rights_pick = ans.guides[0]
        st.caption(L("Related guides", "जुड़ी हुई गाइड", "متعلقہ گائیڈ") + ": " +
                   ", ".join(tr(content.right(x)["title"]) for x in ans.guides))

st.markdown(f"#### {L('Guides', 'गाइड', 'گائیڈز')}")
current = st.session_state.get("rights_pick")
pick = st.selectbox(L("Choose a topic", "विषय चुनें", "موضوع چنیں"), ids,
                    index=ids.index(current) if current in ids else 0,
                    format_func=lambda i: tr(content.right(i)["title"]))
g = content.right(pick)
with st.container(border=True):
    st.markdown(f"### :material/{g['icon']}: {tr(g['title'])}")
    st.caption(tr(g["law"]))
    st.markdown(tr(g["summary"]))
    st.markdown(f"**{L('What the law gives you', 'क़ानून आपको क्या देता है', 'قانون آپ کو کیا دیتا ہے')}**")
    ui.steps(g["points"], numbered=False)
    st.markdown(f"**{L('What to do', 'क्या करें', 'کیا کریں')}**")
    ui.steps(g["steps"])
    ui.helplines(g["helplines"])
    st.link_button(g["link_label"], g["link"], icon=":material/open_in_new:")
    ui.read_aloud("\n".join([tr(g["title"]), tr(g["summary"])] + [tr(s) for s in g["steps"]]), key=f"ra_r_{pick}")
st.page_link(ui.PAGES["letters"], label=L("Write a complaint or letter for this", "इसके लिए शिकायत या पत्र लिखें",
                                          "اس کے لیے شکایت یا خط لکھیں"), icon=":material/edit_document:")
st.caption(t("not_lawyer") + " " + t("checked_on", date=content.checked()))
