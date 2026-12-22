"""Ibtidaa Tech brand constants, SDG colours and page CSS (same look as the other Ibtidaa Tech
Streamlit apps), with Hausla's own touches: quick exit, larger text and a helpline strip."""

from __future__ import annotations

import html
import re

from . import APP_FULL, APP_NAME, APP_VERSION, ASSETS, COMPANY

LOGO_SVG = ASSETS / "logo.svg"
LOGO_PNG = ASSETS / "logo.png"
IBTIDAA_LOGO = ASSETS / "ibtidaa-logo-card.png"
QUICK_EXIT_URL = "https://www.google.com/search?q=weather+today"

BRAND = {"primary": "#0F4784", "primary_dark": "#0A3361", "accent": "#F2A93B", "rose": "#C2185B", "cyan": "#10A6D8",
         "pink": "#E5487B", "green": "#3CB371", "bg": "#F6F8FC", "card": "#FFFFFF", "ink": "#14231F", "muted": "#5B6B7A",
         "border": "#E3E8F0", "ok": "#11845c", "bad": "#b42318"}

SDG = {
    5: {"color": "#FF3A21", "en": "Gender Equality", "hi": "लैंगिक समानता", "ur": "صنفی مساوات"},
    8: {"color": "#A21942", "en": "Decent Work & Economic Growth", "hi": "अच्छा काम और आर्थिक विकास", "ur": "باعزت روزگار اور معاشی ترقی"},
    10: {"color": "#DD1367", "en": "Reduced Inequalities", "hi": "असमानता में कमी", "ur": "عدم مساوات میں کمی"},
    16: {"color": "#00689D", "en": "Peace, Justice & Strong Institutions", "hi": "शांति, न्याय और मज़बूत संस्थाएँ",
         "ur": "امن، انصاف اور مضبوط ادارے"},
}
SDGS = (5, 8, 10, 16)
SDG_URL = "https://sdgs.un.org/goals/goal{n}"
TEXT_SIZES = {"normal": 1.0, "large": 1.15, "xl": 1.3}


def logo_svg(size: int = 46) -> str:
    svg = re.sub(r"<!--.*?-->", "", LOGO_SVG.read_text(encoding="utf-8"), flags=re.DOTALL)
    svg = re.sub(r">\s+<", "><", svg.strip())
    return svg.replace('width="64" height="64"', f'width="{size}" height="{size}"', 1)


def css(scale: float = 1.0) -> str:
    b = BRAND
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap');
html {{ font-size: {16 * scale:.1f}px; }}
.block-container {{ padding-top: 3.2rem; padding-bottom: 1rem; max-width: 1200px; }}
html, body, [class*="css"] {{ font-family: 'Inter', 'Segoe UI', 'Noto Sans Devanagari', 'Noto Naskh Arabic', sans-serif; }}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li, label, .stButton button {{ font-size: {scale:.2f}rem; }}
.hs-header {{ display:flex; align-items:center; gap:14px; padding:14px 20px; margin-bottom:14px;
    background: linear-gradient(110deg, {b['primary']} 0%, {b['primary_dark']} 70%, #0b2f52 100%);
    border-radius:16px; color:#fff; box-shadow:0 6px 20px rgba(15,71,132,.18); }}
.hs-header .t1 {{ font-size:1.45rem; font-weight:700; letter-spacing:.2px; line-height:1.2; }}
.hs-header .t2 {{ font-size:.88rem; opacity:.9; }}
.hs-header a.pill, .hs-header a.pill:hover {{ margin-left:auto; background:{b['accent']}; color:#1b1300 !important;
    font-weight:600; font-size:.78rem; padding:5px 12px; border-radius:999px; white-space:nowrap; text-decoration:none !important; }}
.hs-line {{ height:4px; border-radius:4px; margin:-8px 0 16px 0;
    background:linear-gradient(90deg,#FFFFFF,{b['cyan']} 30%,{b['accent']} 55%,{b['pink']} 75%,{b['green']}); }}
a.hs-exit, a.hs-exit:hover {{ display:block; text-align:center; background:{b['bad']}; color:#fff !important; font-weight:700;
    padding:9px 12px; border-radius:10px; text-decoration:none !important; margin:2px 0 6px 0; }}
a.hs-float {{ position:fixed; top:.55rem; right:3.6rem; z-index:1000002; padding:5px 14px; margin:0; font-size:.85rem;
    box-shadow:0 4px 12px rgba(180,35,24,.35); }}
.hs-help {{ display:flex; flex-wrap:wrap; gap:8px; margin:4px 0 12px 0; }}
.hs-help a {{ display:inline-flex; gap:6px; align-items:center; background:#fff; border:1px solid {b['border']};
    border-left:5px solid {b['rose']}; border-radius:10px; padding:6px 12px; font-size:.88rem; color:{b['ink']} !important;
    text-decoration:none !important; }}
.hs-help a b {{ color:{b['rose']}; font-size:1rem; }}
.hs-card {{ background:{b['card']}; border:1px solid {b['border']}; border-radius:14px; padding:14px 16px;
    box-shadow:0 1px 3px rgba(16,24,40,.05); margin:0 0 10px 0; }}
.hs-card h4 {{ margin:0 0 6px 0; color:{b['primary']}; font-size:1.02rem; }}
.hs-card p {{ margin:0 0 4px 0; color:{b['ink']}; font-size:.93rem; }}
.hs-card .meta {{ color:{b['muted']}; font-size:.82rem; }}
.hs-sdg-card {{ border-left:6px solid var(--c); }}
.hs-hero {{ background: radial-gradient(1200px 300px at 0% 0%, #fdeef4 0%, {b['bg']} 60%); border:1px solid {b['border']};
    border-radius:18px; padding:20px 24px; margin-bottom:12px; }}
.hs-hero h1 {{ color:{b['primary']}; font-size:1.6rem; line-height:1.25; margin:0 0 8px 0; padding:0; }}
.hs-hero p {{ color:{b['ink']}; font-size:.98rem; margin:0; }}
.hs-note {{ background:#FFF4E5; border:1px solid {b['accent']}; border-radius:12px; padding:9px 14px; margin:6px 0; font-size:.92rem; }}
.hs-safe {{ background:#FDEEF4; border:1px solid {b['rose']}; border-radius:12px; padding:10px 14px; margin:6px 0; font-size:.93rem; }}
.hs-safe b {{ color:{b['rose']}; }}
.hs-step {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:9px 14px; margin:6px 0; font-size:.93rem; }}
.hs-step b {{ color:{b['primary']}; }}
.hs-pill {{ display:inline-block; padding:2px 10px; margin:2px 4px 2px 0; border-radius:999px; font-size:.8rem;
    background:#EAF0F8; color:{b['primary']}; border:1px solid {b['border']}; }}
.hs-pill.closed {{ background:#FDECEC; color:{b['bad']}; }}
.hs-pill.announced {{ background:#FFF4E5; color:#8a5300; }}
.hs-pill.open {{ background:#E8F6EF; color:{b['ok']}; }}
.hs-letter {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:16px 18px; white-space:pre-wrap;
    font-size:.95rem; line-height:1.55; }}
.hs-stats {{ display:flex; flex-wrap:wrap; gap:10px; margin:6px 0 12px 0; }}
.hs-stats div {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:8px 14px; min-width:120px; }}
.hs-stats span {{ display:block; color:{b['muted']}; font-size:.78rem; }}
.hs-stats b {{ color:{b['primary']}; font-size:1.15rem; }}
a.hs-sdg {{ display:inline-flex; align-items:center; gap:8px; padding:6px 12px 6px 6px; margin:3px 6px 3px 0; border-radius:999px;
    background:#fff; border:1px solid {b['border']}; font-size:.86rem; color:{b['ink']} !important; text-decoration:none !important; }}
a.hs-sdg b {{ color:#fff; border-radius:999px; padding:2px 9px; font-size:.8rem; }}
.hs-msg {{ border-radius:12px; padding:8px 12px; margin:4px 0; max-width:85%; font-size:.93rem; background:#fff;
    border:1px solid {b['border']}; }}
.hs-msg.me {{ margin-left:auto; background:#EAF0F8; }}
.hs-msg .who {{ color:{b['muted']}; font-size:.75rem; }}
.hs-bar {{ display:grid; grid-template-columns: 9rem 1fr 6rem; gap:10px; align-items:center; margin:6px 0; font-size:.9rem; }}
.hs-bar .track {{ height:14px; background:#EEF2F7; border-radius:4px; overflow:hidden; }}
.hs-bar .track span {{ display:block; height:100%; border-radius:0 4px 4px 0; }}
.hs-bar .v {{ font-variant-numeric: tabular-nums; font-weight:600; text-align:right; }}
.hs-footer {{ margin-top:28px; padding:14px 4px 4px 4px; border-top:1px solid {b['border']}; color:{b['muted']};
    font-size:.84rem; text-align:center; }}
.hs-footer a {{ color:{b['primary']}; text-decoration:none; }}
.hs-status {{ font-size:.82rem; line-height:1.55; color:{b['ink']}; }}
.hs-status .on {{ color:{b['ok']}; font-weight:600; }}
.hs-status .off {{ color:{b['muted']}; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid {b['border']}; border-radius:12px; padding:10px 14px; }}
</style>
"""


def rtl_css() -> str:
    return """<style>
[data-testid="stMain"] [data-testid="stMarkdownContainer"], [data-testid="stMain"] label,
[data-testid="stMain"] [data-testid="stCaptionContainer"], [data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { direction: rtl; text-align: right;
  font-family: 'Noto Naskh Arabic', 'Noto Nastaliq Urdu', serif; }
.hs-footer, .hs-header, .hs-header * { direction: ltr; }
.hs-header div { text-align: left; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { direction: ltr; text-align: right; }
.hs-msg.me { margin-left: 0; margin-right: auto; }
[data-testid="stButtonGroup"] { direction: ltr; }
.hs-bar .v { text-align: left; }
</style>"""


def header_html(tagline: str, by: str) -> str:
    return (f'<div class="hs-header">{logo_svg(46)}<div><div class="t1">{html.escape(APP_FULL)}</div>'
            f'<div class="t2">{html.escape(tagline)}</div></div>'
            f'<a class="pill" href="{COMPANY["website"]}" target="_blank">{html.escape(by)}</a></div><div class="hs-line"></div>')


def footer_html(year: int, rights: str) -> str:
    c = COMPANY
    return (f'<div class="hs-footer">&copy; {year} {html.escape(rights)}<br>'
            f'<a href="{c["website"]}" target="_blank">ibtidaatech.com</a> &middot; <a href="mailto:{c["email"]}">{c["email"]}</a>'
            f' &middot; <a href="{c["linkedin"]}" target="_blank">LinkedIn</a> &middot; <a href="{c["youtube"]}" target="_blank">'
            f'YouTube</a> &middot; <a href="{c["instagram"]}" target="_blank">Instagram</a> &middot; <a href="{c["whatsapp"]}" '
            f'target="_blank">WhatsApp</a> &middot; {html.escape(APP_NAME)} v{APP_VERSION}</div>')


def quick_exit_html(label: str) -> str:
    # target _top replaces the whole page, so the back button does not return to Hausla's last screen.
    return f'<a class="hs-exit" href="{QUICK_EXIT_URL}" target="_top" rel="noreferrer">{html.escape(label)}</a>'


def floating_exit_html(label: str, tip: str = "") -> str:
    """A Quick exit button pinned to the top of every page, also on phones where the sidebar is closed."""
    return (f'<a class="hs-exit hs-float" href="{QUICK_EXIT_URL}" target="_top" rel="noreferrer" '
            f'title="{html.escape(tip or label)}">{html.escape(label)}</a>')


def sdg_badges(lang: str = "en") -> str:
    return "".join(f'<a class="hs-sdg" href="{SDG_URL.format(n=g)}" target="_blank"><b style="background:{SDG[g]["color"]}">'
                   f'SDG {g}</b>{html.escape(SDG[g].get(lang) or SDG[g]["en"])}</a>' for g in SDGS)


def card(title: str, body: str, meta: str = "", color: str | None = None) -> str:
    style = f' style="--c:{color}"' if color else ""
    cls = "hs-card hs-sdg-card" if color else "hs-card"
    m = f'<div class="meta">{html.escape(meta)}</div>' if meta else ""
    return f'<div class="{cls}"{style}><h4>{html.escape(title)}</h4><p>{html.escape(body)}</p>{m}</div>'
