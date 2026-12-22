"""Hausla: Women Rise Hub - safety, rights, schemes, work, money, mentors and community for
women and girls in India, aged 13 to 100. By Ibtidaa Tech.

Entry point for Streamlit:  streamlit run app.py
MCP server (Claude Desktop, VS Code ...):  python mcp_server.py
"""

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Hausla: Women Rise Hub · Ibtidaa Tech",
    page_icon=str(ROOT / "assets" / "logo.png"),
    layout="wide",
    initial_sidebar_state="auto",
    menu_items={
        "About": "Hausla: Women Rise Hub by Ibtidaa Tech, From Beginning to Impact. https://ibtidaatech.com",
        "Report a bug": "mailto:ibtidaatech@gmail.com",
    },
)

from hausla import branding, ui  # noqa: E402  (after set_page_config)

if branding.LOGO_PNG.exists():
    st.logo(str(branding.LOGO_PNG), link="https://ibtidaatech.com", size="large")

ui.keep_widget_state()
ui.inject_css()
t = ui.t
P = ui.PAGES


def page(key: str, icon: str, url: str, default: bool = False):
    return st.Page(P[key], title=t(f"nav_{key}"), icon=f":material/{icon}:", url_path=url, default=default)


pages = {
    t("sec_help"): [
        page("home", "home", "home", default=True),
        page("safety", "emergency", "safety"),
        page("rights", "balance", "rights"),
        page("letters", "edit_document", "letters"),
        page("digital", "phonelink_lock", "digital"),
    ],
    t("sec_grow"): [
        page("schemes", "redeem", "schemes"),
        page("work", "work", "work"),
        page("money", "savings", "money"),
        page("business", "storefront", "business"),
    ],
    t("sec_community"): [
        page("mentors", "diversity_3", "mentors"),
        page("stories", "auto_stories", "stories"),
        page("reviews", "reviews", "reviews"),
    ],
    t("sec_wellbeing"): [
        page("wellness", "spa", "wellness"),
        page("leaders", "star", "leaders"),
    ],
    t("sec_more"): [
        page("impact", "insights", "impact"),
        page("account", "manage_accounts", "account"),
        page("feedback", "rate_review", "feedback"),
        page("about", "info", "about"),
    ],
}
if ui.is_admin():
    pages[t("sec_more")].append(page("admin", "admin_panel_settings", "admin"))

nav = st.navigation(pages, position="sidebar")
ui.sidebar()
ui.header()
nav.run()
ui.footer()
