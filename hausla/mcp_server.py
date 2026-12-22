"""Hausla MCP server (official MCP Python SDK). Women's safety, rights, schemes, work and money
tools for Claude Desktop, Claude Code, VS Code, Cursor or any MCP app:

    python mcp_server.py               # stdio
    python mcp_server.py --http        # Streamable HTTP on http://127.0.0.1:8000/mcp

Everything here is read-only and works offline from Hausla's checked data; nothing is stored."""

from __future__ import annotations

import argparse
from datetime import date
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from . import APP_FULL, APP_NAME, APP_VERSION, REPO_URL, ai, content, tools

TOOLS = ("helplines", "list_rights", "rights_guide", "find_schemes", "wage_gap", "maternity_leave", "ssy_savings", "loan_emi",
         "safety_plan", "digital_safety", "letter_draft")
OFFLINE = ToolAnnotations(readOnlyHint=True, openWorldHint=False, idempotentHint=True)
Lang = Literal["en", "hi", "ur"]
Band = Literal["13-17", "18-25", "26-59", "60+"]
INSTRUCTIONS = (
    "Hausla helps women and girls in India (ages 13 to 100) with safety, rights, schemes, work and money. Tools: helplines "
    "for an age group (helplines), the list of rights guides (list_rights) and one guide (rights_guide), government schemes "
    "for a situation (find_schemes), the gender pay gap from official survey data (wage_gap), a maternity leave plan "
    "(maternity_leave), Sukanya Samriddhi savings (ssy_savings), loan EMI (loan_emi), a safety plan (safety_plan), steps for "
    "online abuse (digital_safety) and a complaint or letter draft (letter_draft). If anyone is in danger, tell them to "
    "call 112 first. Facts were checked on " + content.checked() + "; tell users to confirm at the official link."
)


def _guide_dict(g: dict, lang: str) -> dict:
    return {"id": g["id"], "title": content.tr(g["title"], lang), "law": content.tr(g["law"], lang),
            "summary": content.tr(g["summary"], lang), "points": [content.tr(p, lang) for p in g["points"]],
            "steps": [content.tr(s, lang) for s in g["steps"]],
            "helplines": [{"number": h["number"], "name": content.tr(h["name"], lang)}
                          for h in (content.helpline(x) for x in g["helplines"]) if h],
            "official_link": g["link"], "for_ages": g["ages"]}


def build_server(log_level: str = "INFO") -> MCPServer:
    server = MCPServer(APP_NAME, title=APP_FULL, instructions=INSTRUCTIONS, website_url=REPO_URL, version=APP_VERSION,
                       log_level=log_level)

    @server.tool(annotations=OFFLINE)
    def helplines(age_band: Band | None = None, lang: Lang = "en") -> dict:
        """Free Indian helplines for women and girls (112, 181, NCW 14490, CHILDLINE 1098, cyber crime 1930, Tele-MANAS
        14416, legal aid 15100, Elderline 14567), ordered for the age group."""
        return {"checked": content.checked(), "helplines": [
            {"number": h["number"], "name": content.tr(h["name"], lang), "what": content.tr(h["what"], lang),
             "hours": h["hours"]} for h in content.helplines_for(age_band)]}

    @server.tool(annotations=OFFLINE)
    def list_rights(age_band: Band | None = None, lang: Lang = "en") -> dict:
        """The rights guides that fit an age group: id, title and the law behind each."""
        return {"guides": [{"id": g["id"], "title": content.tr(g["title"], lang), "law": content.tr(g["law"], lang)}
                           for g in content.rights_for(age_band)]}

    @server.tool(annotations=OFFLINE)
    def rights_guide(topic: Annotated[str, Field(description="A guide id from list_rights, or a question in words")],
                     lang: Lang = "en", age_band: Band | None = None) -> dict:
        """One rights guide in plain words: the law (BNS 2023, POSH Act, labour codes, DV Act and more), key points,
        what to do step by step, helplines and the official link. A question finds the closest guides."""
        g = content.right(topic.strip())
        if g:
            return _guide_dict(g, lang)
        ids = ai.match_guides(topic, age_band)
        if not ids:
            raise ToolError("No guide matched. Call list_rights to see the topics.")
        return {"matches": [_guide_dict(content.right(i), lang) for i in ids]}

    @server.tool(annotations=OFFLINE)
    def find_schemes(age_band: Band | None = None,
                     situations: Annotated[list[str], Field(description="Any of: student, job, business, shg, pregnant, "
                                                            "daughter, low_income, widow, senior, violence")] | None = None,
                     lang: Lang = "en", include_closed: bool = False) -> dict:
        """Government schemes for women and girls that fit the age group and situations, with the benefit, who can get
        it, how to apply and the official link. Status is open, announced or closed."""
        bad = [s for s in situations or [] if s not in content.situations()]
        if bad:
            raise ToolError(f"Unknown situations: {', '.join(bad)}")
        return {"checked": content.checked(), "schemes": [
            {"id": s["id"], "name": content.tr(s["name"], lang), "status": s["status"],
             "benefit": content.tr(s["benefit"], lang), "who": content.tr(s["who"], lang), "how": content.tr(s["how"], lang),
             "link": s["link"]} for s in content.find_schemes(age_band, situations, include_closed)]}

    @server.tool(annotations=OFFLINE)
    def wage_gap(kind: Literal["regular", "self", "casual"] = "regular",
                 your_pay: Annotated[float | None, Field(ge=0, description="Your pay: per month, or per day for casual")] = None
                 ) -> dict:
        """The gender pay gap in India from PLFS 2025 (MoSPI): average men's and women's earnings for regular salaried,
        self-employed or casual work, and how your pay compares."""
        r = tools.wage_gap(kind, your_pay)
        return {"source": tools.PLFS_SOURCE, "kind": r.kind, "unit": r.unit, "men_average": r.men,
                "women_average": r.women, "gap_percent": r.national_gap, "your_pay": r.yours,
                "yours_as_percent_of_men": r.vs_men, "yours_as_percent_of_women": r.vs_women,
                "gap_cost_per_year": r.lost_per_year}

    @server.tool(annotations=OFFLINE)
    def maternity_leave(due_date: Annotated[str, Field(description="Expected delivery or adoption date, YYYY-MM-DD")],
                        weeks_before: Annotated[int, Field(ge=0, le=8)] = 8,
                        days_worked_last_12_months: Annotated[int, Field(ge=0, le=366)] = 80,
                        adoption: bool = False) -> dict:
        """Maternity leave dates under the Code on Social Security, 2020: 26 weeks (up to 8 before delivery), or 12
        weeks for adoption or a commissioning mother, with the 80-day eligibility rule."""
        try:
            due = date.fromisoformat(due_date)
        except ValueError as exc:
            raise ToolError("due_date must be YYYY-MM-DD.") from exc
        p = tools.maternity_plan(due, weeks_before, days_worked_last_12_months, adoption)
        return {"start": p.start.isoformat(), "end": p.end.isoformat(), "back_to_work": p.back_to_work.isoformat(),
                "weeks": p.weeks, "weeks_before": p.weeks_before, "eligible": p.eligible,
                "rule": "Paid leave needs at least 80 days of work for the employer in the 12 months before."}

    @server.tool(annotations=OFFLINE)
    def ssy_savings(yearly_deposit: Annotated[float, Field(ge=250, le=150000)],
                    girl_age: Annotated[int, Field(ge=0, le=9)], rate: float = 8.2) -> dict:
        """Sukanya Samriddhi Yojana projection: deposits for 15 years, maturity 21 years after opening, at the current
        8.2% rate unless another rate is given. The girl must be under 10 when the account opens."""
        return tools.ssy_projection(yearly_deposit, girl_age, rate)

    @server.tool(annotations=OFFLINE)
    def loan_emi(amount: Annotated[float, Field(gt=0)], annual_rate: Annotated[float, Field(ge=0, le=60)],
                 months: Annotated[int, Field(ge=1, le=360)]) -> dict:
        """Monthly instalment (EMI), total paid and total interest for a loan."""
        return tools.emi(amount, annual_rate, months)

    @server.tool(annotations=OFFLINE)
    def safety_plan(lang: Lang = "en") -> dict:
        """A safety plan for someone facing violence at home, warning signs of abuse, and how to help a friend."""
        g = content.guides()
        return {"safety_plan": [content.tr(x, lang) for x in g["safety_plan"]],
                "warning_signs": [content.tr(x, lang) for x in g["signs"]],
                "help_a_friend": [content.tr(x, lang) for x in g["help_friend"]],
                "helplines": ["112", "181", "14490"]}

    @server.tool(annotations=OFFLINE)
    def digital_safety(problem: Literal["sextortion", "deepfake", "stalking", "hacked", "fraud", "bullying"],
                       lang: Lang = "en") -> dict:
        """Step-by-step help for online abuse: threats to share photos, deepfakes, stalking, hacked accounts, money fraud
        and bullying (cyber crime helpline 1930, cybercrime.gov.in, 24-hour takedown rules)."""
        g = next(x for x in content.guides()["digital"] if x["id"] == problem)
        return {"title": content.tr(g["title"], lang), "steps": [content.tr(s, lang) for s in g["steps"]]}

    @server.tool(annotations=OFFLINE)
    def letter_draft(kind: Literal["police", "posh", "dv", "maintenance", "rti", "pay", "cyber", "leave"],
                     name: str = "", address: str = "", place: str = "", org: str = "", facts: str = "",
                     when: str = "") -> dict:
        """A formal letter template: police FIR request (Zero FIR under BNSS 173), workplace harassment complaint (POSH),
        domestic violence application, maintenance (BNSS 144), RTI, equal pay, cyber crime or maternity leave.
        Missing details stay as [placeholders]."""
        d = {"name": name, "address": address, "place": place, "org": org, "facts": facts, "when": when}
        return {"to": ai.LETTER_TO[kind].format(place=place or "[place]", org=org or "[organisation]"),
                "subject": ai.LETTER_SUBJECT[kind], "letter": ai.letter_template(kind, d)}

    @server.resource("hausla://helplines", name="helplines", title="Helplines", mime_type="application/json",
                     description="Every helpline Hausla lists, with numbers and hours")
    def helpline_list() -> dict:
        return {"checked": content.checked(), "items": [
            {"number": h["number"], "name": h["name"]["en"], "hours": h["hours"]} for h in content.helplines()]}

    @server.resource("hausla://about", name="about", title="About Hausla", mime_type="text/markdown",
                     description="What Hausla is and the SDGs it serves")
    def about() -> str:
        return (f"# {APP_FULL}\n\nA free hub for women and girls in India, aged 13 to 100, by Ibtidaa Tech. It serves "
                "UN SDG 5 (Gender Equality), SDG 8 (Decent Work), SDG 10 (Reduced Inequalities) and SDG 16 (Peace, Justice "
                f"and Strong Institutions).\n\nSource code: {REPO_URL}")

    @server.prompt(title="Know my rights")
    def know_my_rights(situation: str, lang: str = "en") -> str:
        return (f"Use rights_guide with this situation, then helplines. Answer in language '{lang}' with: what the law "
                "says, what to do now step by step, who to call, and the official link. If there is danger, start with 112."
                f"\n\nSituation: {situation}")

    @server.prompt(title="Schemes for me")
    def schemes_for_me(about_me: str, lang: str = "en") -> str:
        return ("Work out my age group and situations from what I say, call find_schemes, and list the 5 best fits with "
                f"benefit, how to apply and the link. Answer in language '{lang}'.\n\nAbout me: {about_me}")

    return server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Hausla MCP server (women's safety, rights, schemes and money tools).")
    parser.add_argument("--http", action="store_true", help="serve Streamable HTTP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = build_server()
    if args.http:
        print(f"Hausla MCP server on http://{args.host}:{args.port}/mcp  (Ctrl+C to stop)", flush=True)
        server.run("streamable-http", host=args.host, port=args.port)
    else:
        server.run("stdio")


if __name__ == "__main__":
    main()
