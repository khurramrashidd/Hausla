"""Streamlit glue: language, text size, sign-in and profile, limits, storage, shared widgets,
sidebar, header and footer."""

from __future__ import annotations

import html
import os
import time
import uuid
from datetime import datetime

import streamlit as st

from . import APP_NAME, branding, components, config, content, i18n, llm, services, store
from .guard import UsageGuard

PAGES = {
    "home": "views/home.py",
    "safety": "views/safety.py",
    "rights": "views/rights.py",
    "letters": "views/letters.py",
    "digital": "views/digital.py",
    "schemes": "views/schemes.py",
    "work": "views/work.py",
    "money": "views/money.py",
    "business": "views/business.py",
    "mentors": "views/mentors.py",
    "stories": "views/stories.py",
    "reviews": "views/reviews.py",
    "wellness": "views/wellness.py",
    "leaders": "views/leaders.py",
    "impact": "views/impact.py",
    "account": "views/account.py",
    "feedback": "views/feedback.py",
    "about": "views/about.py",
    "admin": "views/admin.py",
}
LANG_SPEECH = {"en": "en-IN", "hi": "hi-IN", "ur": "ur-IN"}


# ------------------------------------------------------------------ language and text size
def lang() -> str:
    value = st.session_state.get("lang", "en")
    return value if value in i18n.LANGUAGES else "en"


def t(key: str, **kwargs) -> str:
    return i18n.translate(key, lang(), **kwargs)


def L(en: str, hi: str, ur: str) -> str:
    """Page text written in all three languages at the place it is used."""
    return {"en": en, "hi": hi, "ur": ur}[lang()]


def tr(value) -> str:
    return content.tr(value, lang())


def rtl() -> bool:
    return lang() == "ur"


def esc(text) -> str:
    return html.escape(str(text or ""))


PERSIST = ("lang", "text_size", "guest_band")


def keep_widget_state() -> None:
    """Keep the sidebar choices when the visitor moves between pages."""
    st.session_state._login_n = 0
    st.session_state.setdefault("lang", "en")
    st.session_state.setdefault("text_size", "normal")
    for key in PERSIST:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]
    for key in [k for k in list(st.session_state) if str(k).endswith("_next")]:
        st.session_state[str(key)[:-5]] = st.session_state.pop(key)


# ------------------------------------------------------------------ shared objects
@st.cache_resource(show_spinner=False)
def guard() -> UsageGuard:
    return UsageGuard()


@st.cache_resource(show_spinner=False)
def _store():
    return store.open_store()


def db():
    return _store()


def visitor_id() -> str:
    if "visitor" not in st.session_state:
        st.session_state.visitor = uuid.uuid4().hex
    return st.session_state.visitor


# ------------------------------------------------------------------ sign-in
def dev_login() -> bool:
    """HAUSLA_DEV_LOGIN=1 lets you sign in with any email on your own computer, to test without Google.
    Never set it on Streamlit Cloud."""
    return os.environ.get("HAUSLA_DEV_LOGIN", "") == "1"


def signed_in() -> bool:
    if dev_login():
        return bool(st.session_state.get("dev_email"))
    if not config.auth_configured():
        return False
    try:
        return bool(st.user.is_logged_in)
    except Exception:  # noqa: BLE001
        return False


def email() -> str:
    if not signed_in():
        return ""
    if dev_login():
        return st.session_state.get("dev_email", "").strip().lower()
    return str(getattr(st.user, "email", "") or "").strip().lower()


def google_name() -> str:
    if dev_login():
        return st.session_state.get("dev_email", "").split("@")[0].title()
    return str(getattr(st.user, "name", "") or "") if signed_in() else ""


def uid() -> str:
    return services.uid_of(email()) if signed_in() else ""


def me() -> dict | None:
    """The signed-in member's profile, read at most once a minute per visitor (saves Firestore reads)."""
    if not signed_in():
        return None
    who, now = uid(), time.monotonic()
    hit = st.session_state.get("_me")
    if hit and hit[0] == who and now - hit[1] < 60:
        return hit[2]
    p = services.profile(db(), who)
    st.session_state._me = (who, now, p)
    return p


def forget_me() -> None:
    st.session_state.pop("_me", None)


def is_admin() -> bool:
    return signed_in() and email() in config.admin_emails()


def band() -> str | None:
    p = me()
    if p:
        return p.get("band")
    value = st.session_state.get("guest_band")
    return value if value in services.AGE_BANDS else None


def minor() -> bool:
    return band() == "13-17"


def login_button(key: str = "login") -> None:
    if dev_login():
        with st.form(f"dev_{key}", border=False):
            value = st.text_input(t("dev_email"), placeholder="you@example.com")
            if st.form_submit_button(t("sign_in"), icon=":material/login:") and "@" in value:
                st.session_state.dev_email = value.strip().lower()
                st.rerun()
        return
    if not config.auth_configured():
        st.caption(t("signin_off"))
        return
    if st.button(t("sign_in_google"), key=key, icon=":material/login:", type="primary", width="stretch"):
        # A flat [auth] table (as written by scripts/firebase_setup.py) is the default provider; [auth.google] is named.
        if "google" in st.secrets.get("auth", {}):
            st.login("google")
        else:
            st.login()


def logout() -> None:
    forget_me()
    if dev_login():
        st.session_state.pop("dev_email", None)
        st.rerun()
    st.logout()


def need_profile(reason: str = "") -> dict | None:
    """Show sign-in or the short profile form when the page needs an account. Returns the profile or None."""
    if not signed_in():
        st.markdown(f'<div class="hs-note">{esc(reason or t("need_signin"))}</div>', unsafe_allow_html=True)
        st.session_state._login_n = st.session_state.get("_login_n", 0) + 1
        login_button(key=f"login_{st.session_state._login_n}")
        return None
    p = me()
    if p is None:
        profile_form()
        return None
    if services.blocked(p):
        st.error(t("err_blocked"))
        return None
    return p


def profile_form(existing: dict | None = None) -> None:
    st.markdown(f"#### {t('profile_title')}")
    st.caption(t("profile_why"))
    with st.form("profile_form"):
        name = st.text_input(t("f_name"), value=(existing or {}).get("name") or google_name(), max_chars=40)
        bands = list(services.AGE_BANDS)
        cur = (existing or {}).get("band") or st.session_state.get("guest_band") or "18-25"
        b = st.radio(t("f_band"), bands, index=bands.index(cur) if cur in bands else 1,
                     format_func=lambda x: t(f"band_{x}"), horizontal=True)
        city = st.text_input(t("f_city"), value=(existing or {}).get("city", ""), max_chars=40)
        st.caption(t("profile_private"))
        if st.form_submit_button(t("save"), type="primary", icon=":material/check:"):
            try:
                services.save_profile(db(), uid(), name, b, city, lang())
                forget_me()
                st.session_state.guest_band = b
                st.success(t("saved"))
                st.rerun()
            except services.Problem as exc:
                problem(exc)


# ------------------------------------------------------------------ limits
def use_ai() -> bool:
    action = "ai_signed" if signed_in() else "ai"
    who = uid() or visitor_id()
    if guard().try_use(who, action):
        services.bump(db(), "ai")
        return True
    st.warning(t("limit_ai", minutes=guard().minutes_until_free(who, action)))
    return False


def use_post() -> bool:
    who = uid() or visitor_id()
    if guard().try_use(who, "posts"):
        return True
    st.warning(t("limit_posts", minutes=guard().minutes_until_free(who, "posts")))
    return False


def ai_gate():
    """Pass as allow_cloud= to the AI helpers: the daily cloud check, or False when this visitor's hourly limit is used
    (then the helpers answer from built-in rules)."""
    return allow_cloud if use_ai() else False


def allow_cloud() -> bool:
    return guard().allow_daily("cloud_text")


def problem(exc: services.Problem) -> None:
    st.error(t(exc.key))


# ------------------------------------------------------------------ shared widgets
def hero(title: str, text: str) -> None:
    st.markdown(f'<div class="hs-hero"><h1>{esc(title)}</h1><p>{esc(text)}</p></div>', unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="hs-note">{esc(text)}</div>', unsafe_allow_html=True)


def safe_note(title: str, text: str) -> None:
    st.markdown(f'<div class="hs-safe"><b>{esc(title)}</b> {esc(text)}</div>', unsafe_allow_html=True)


def steps(lines: list, numbered: bool = True) -> None:
    out = []
    for i, line in enumerate(lines, 1):
        text = tr(line) if isinstance(line, dict) else str(line)
        lead = f"<b>{i}.</b> " if numbered else "<b>&bull;</b> "
        out.append(f'<div class="hs-step">{lead}{esc(text)}</div>')
    st.markdown("".join(out), unsafe_allow_html=True)


def helpline_html(ids_or_rows) -> str:
    rows = [content.helpline(h) if isinstance(h, str) else h for h in ids_or_rows]
    links = [f'<a href="tel:{esc(h["tel"])}"><b>{esc(h["number"])}</b>{esc(tr(h["name"]))}</a>' for h in rows if h]
    return f'<div class="hs-help">{"".join(links)}</div>'


def helplines(ids_or_rows) -> None:
    st.markdown(helpline_html(ids_or_rows), unsafe_allow_html=True)


def quick_exit() -> None:
    st.markdown(branding.quick_exit_html(t("quick_exit")), unsafe_allow_html=True)


def read_aloud(text: str, key: str) -> None:
    components.read_aloud(text, LANG_SPEECH[lang()], t("read_aloud"), t("stop"), key=key, novoice=t("no_voice"))


def ai_note(ans) -> None:
    if getattr(ans, "crisis", False):
        return
    who = llm.PROVIDER_LABELS.get(ans.provider, ans.provider) if ans.provider != "rules" else t("builtin")
    st.caption(t("written_by", who=who) + " " + t("ai_check"))


def show_answer(ans, key: str) -> None:
    if ans.crisis:
        st.error(ans.text)
        helplines(["14416", "112", "1098"])
        return
    st.markdown(f'<div class="hs-letter" dir="auto">{esc(ans.text)}</div>', unsafe_allow_html=True)
    ai_note(ans)
    read_aloud(ans.text, key=f"ra_{key}")


def report_button(coll: str, item_id: str, key: str) -> None:
    if not signed_in():
        return
    with st.popover(t("report"), icon=":material/flag:"):
        reason = st.text_input(t("report_why"), key=f"rw_{key}", max_chars=300)
        if st.button(t("report_send"), key=f"rb_{key}"):
            try:
                services.report(db(), uid(), coll, item_id, reason)
                st.success(t("report_done"))
            except services.Problem as exc:
                problem(exc)


def pill(text: str, kind: str = "") -> str:
    return f'<span class="hs-pill {kind}">{esc(text)}</span>'


def stats(items: list[tuple[str, object]]) -> None:
    cells = "".join(f"<div><span>{esc(k)}</span><b>{esc(v)}</b></div>" for k, v in items)
    st.markdown(f'<div class="hs-stats">{cells}</div>', unsafe_allow_html=True)


def rupees(n: float) -> str:
    n = round(float(n))
    s = str(abs(int(n)))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("-₹" if n < 0 else "₹") + s


# ------------------------------------------------------------------ chrome
def inject_css() -> None:
    scale = branding.TEXT_SIZES.get(st.session_state.get("text_size", "normal"), 1.0)
    st.markdown(branding.css(scale), unsafe_allow_html=True)
    if rtl():
        st.markdown(branding.rtl_css(), unsafe_allow_html=True)


def header() -> None:
    exit_button = branding.floating_exit_html(t("quick_exit"), t("quick_exit_help"))
    st.markdown(branding.header_html(t("tagline"), t("by")) + exit_button, unsafe_allow_html=True)


def footer() -> None:
    st.caption(t("disclaimer", date=content.checked()))
    st.markdown(branding.footer_html(datetime.now().year, t("rights")), unsafe_allow_html=True)


def services_html() -> str:
    on = llm.configured()
    out = []
    for name in llm.ORDER:
        state = f'<span class="on">{esc(t("ai_on"))}</span>' if on[name] else f'<span class="off">{esc(t("ai_no_key"))}</span>'
        out.append(f"{esc(llm.PROVIDER_LABELS[name])}: {state}")
    out.append(f"{esc(t('builtin'))}: <span class=\"on\">{esc(t('ai_on'))}</span>")
    store_kind = "Firestore" if isinstance(db(), store.FirestoreStore) else t("memory_store")
    out.append(f"{esc(t('storage'))}: <b>{esc(store_kind)}</b>")
    return '<div class="hs-status">' + "<br>".join(out) + "</div>"


def sidebar() -> None:
    with st.sidebar:
        st.segmented_control(t("ui_language"), list(i18n.LANGUAGES), key="lang", format_func=i18n.LANGUAGES.get,
                             required=True)
        st.segmented_control(t("text_size"), list(branding.TEXT_SIZES), key="text_size",
                             format_func=lambda k: t(f"size_{k}"), required=True)
        st.divider()
        p = me()
        if signed_in():
            st.markdown(f"**{esc((p or {}).get('name') or google_name())}**")
            if p:
                st.caption(t(f"band_{p['band']}") + (f" · {p['city']}" if p.get("city") else ""))
            if st.button(t("sign_out"), icon=":material/logout:", width="stretch"):
                logout()
        else:
            st.markdown(f"**{t('who_using')}**")
            st.selectbox(t("f_band"), [""] + list(services.AGE_BANDS), key="guest_band",
                         format_func=lambda x: t(f"band_{x}") if x else t("band_any"), label_visibility="collapsed")
            login_button(key="login_sidebar")
            st.caption(t("signin_why"))
        st.divider()
        st.markdown(f"**{t('sb_help')}**")
        rows = content.helplines_for(band())[:5]
        st.markdown(helpline_html(rows), unsafe_allow_html=True)
        with st.expander(t("ai_services")):
            st.markdown(services_html(), unsafe_allow_html=True)
        st.divider()
        if branding.IBTIDAA_LOGO.exists():
            st.image(str(branding.IBTIDAA_LOGO), width="stretch")
        st.caption(f"{APP_NAME} · Ibtidaa Tech")
