import streamlit as st

from hausla import branding, content, ui

t, L, tr = ui.t, ui.L, ui.tr

ui.hero(t("nav_leaders"),
        L("Women who opened doors so others could walk through. Short, checked facts about what each one did.",
          "वे महिलाएँ जिन्होंने दरवाज़े खोले ताकि दूसरी आगे बढ़ सकें। हर एक ने क्या किया, इस पर छोटे, जाँचे हुए तथ्य।",
          "وہ خواتین جنہوں نے دروازے کھولے تاکہ دوسری آگے بڑھ سکیں۔ ہر ایک نے کیا کیا، اس پر مختصر، جانچے ہوئے حقائق۔"))
cols = st.columns(3)
for i, w in enumerate(content.guides()["leaders"]):
    with cols[i % 3]:
        st.markdown(branding.card(w["name"], tr(w["what"])), unsafe_allow_html=True)
st.page_link(ui.PAGES["stories"], label=L("Read stories of courage from women like you", "आप जैसी महिलाओं की हिम्मत की कहानियाँ पढ़ें",
                                          "آپ جیسی خواتین کی ہمت کی کہانیاں پڑھیں"), icon=":material/auto_stories:")
