import streamlit as st

from hausla import services, ui

t, L = ui.t, ui.L

ui.hero(t("nav_feedback"),
        L("Tell us what helped, what did not, and what Hausla should add next.", "बताइए क्या काम आया, क्या नहीं, और हौसला में आगे क्या जुड़ना चाहिए।",
          "بتائیے کیا کام آیا، کیا نہیں، اور حوصلہ میں آگے کیا شامل ہونا چاہیے۔"))
with st.form("feedback", clear_on_submit=True):
    stars = st.feedback("stars")
    text = st.text_area(L("Your thoughts", "आपके विचार", "آپ کے خیالات"), max_chars=1500, height=140)
    st.caption(L("Please do not write personal details here.", "कृपया यहाँ निजी जानकारी न लिखें।", "براہِ کرم یہاں ذاتی معلومات نہ لکھیں۔"))
    go = st.form_submit_button(L("Send", "भेजें", "بھیجیں"), type="primary", icon=":material/send:")
if go and ui.use_post():
    try:
        services.add_feedback(ui.db(), ui.uid() or None, (stars + 1) if stars is not None else 0, text, ui.lang())
        st.success(L("Thank you. We read every message.", "धन्यवाद। हम हर संदेश पढ़ते हैं।", "شکریہ۔ ہم ہر پیغام پڑھتے ہیں۔"))
    except services.Problem as exc:
        ui.problem(exc)
st.caption(L("You can also write to", "आप यहाँ भी लिख सकती हैं", "آپ یہاں بھی لکھ سکتی ہیں") + " ibtidaatech@gmail.com")
