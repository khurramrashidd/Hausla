"""Printable PDFs of a letter, complaint or resume, with Ibtidaa Tech branding. fpdf2 with
HarfBuzz shaping and Noto fonts, so Hindi and right-to-left Urdu print correctly."""

from __future__ import annotations

from datetime import date

from fpdf import FPDF

from . import APP_FULL, APP_URL, ASSETS, COMPANY, FONTS

NAVY = (15, 71, 132)
AMBER = (242, 169, 59)
INK = (20, 35, 31)
MUTED = (91, 107, 122)
FONT_FILES = {
    "Latin": ("NotoSans-Regular.ttf", "NotoSans-Bold.ttf"),
    "Deva": ("NotoSansDevanagari-Regular.ttf", "NotoSansDevanagari-Bold.ttf"),
    "Arab": ("NotoNaskhArabic-Regular.ttf", "NotoNaskhArabic-Bold.ttf"),
}


def has_arabic(text: str) -> bool:
    return any("\u0600" <= ch <= "\u06ff" or "\ufb50" <= ch <= "\ufeff" for ch in text or "")


def family(text: str) -> str:
    if has_arabic(text):
        return "Arab"
    if any("\u0900" <= ch <= "\u097f" for ch in text or ""):
        return "Deva"
    return "Latin"


class Doc(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        for fam, (reg, bold) in FONT_FILES.items():
            self.add_font(fam, "", str(FONTS / reg))
            self.add_font(fam, "B", str(FONTS / bold))
        self.set_fallback_fonts(["Latin", "Deva", "Arab"], exact_match=False)
        self.set_auto_page_break(True, margin=20)
        self.set_margins(18, 22, 18)

    def header(self):
        self.set_fill_color(*NAVY)
        self.rect(0, 0, self.w, 9, "F")
        self.set_fill_color(*AMBER)
        self.rect(0, 9, self.w, 1.1, "F")

    def footer(self):
        self.set_y(-14)
        self.set_text_shaping(False)
        self.set_font("Latin", "", 7.5)
        self.set_text_color(*MUTED)
        self.cell(0, 5, f"Prepared with {APP_FULL} by {COMPANY['name']} · {APP_URL} · Check every detail before you send it.",
                  align="C")

    def para(self, text: str, size: float = 10.5, bold: bool = False, color=INK, gap: float = 1.5):
        for line in (text or "").split("\n"):
            rtl = has_arabic(line)
            self.set_text_shaping(True, direction="rtl" if rtl else "ltr")
            self.set_font(family(line), "B" if bold else "", size)
            self.set_text_color(*color)
            self.multi_cell(self.epw, size * 0.52, line or " ", align="R" if rtl else "L", new_x="LMARGIN", new_y="NEXT")
        self.ln(gap)


def document(title: str, body: str, kind: str = "letter") -> bytes:
    """A one- or two-page PDF. `kind` is 'letter' or 'resume' (resume headings in capitals become bold)."""
    pdf = Doc()
    pdf.add_page()
    logo = ASSETS / "logo.png"
    if logo.exists():
        pdf.image(str(logo), x=pdf.w - 18 - 14, y=14, w=14, h=14)
    pdf.set_y(16)
    pdf.para(title, size=13, bold=True, color=NAVY, gap=0.5)
    pdf.para(date.today().strftime("%d %B %Y"), size=8.5, color=MUTED, gap=4)
    if kind == "resume":
        for block in body.split("\n\n"):
            lines = block.split("\n")
            head = lines[0].strip()
            if head.isupper() and len(head) < 30:
                pdf.para(head, size=10.5, bold=True, color=NAVY, gap=0.3)
                pdf.para("\n".join(lines[1:]), size=10, gap=2.5)
            else:
                pdf.para(block, size=10, gap=2.5)
    else:
        pdf.para(body, size=10.5, gap=2)
    return bytes(pdf.output())
