# Hausla: Women Rise Hub

**Safety, rights, schemes, work, money, mentors and community for every woman and girl in India, aged 13 to 100.**
A product of [Ibtidaa Tech](https://ibtidaatech.com) · *From Beginning to Impact*

**Live app:** https://hausla.streamlit.app

*Hausla* (हौसला / حوصلہ) means courage. The app works in **English, Hindi and Urdu**, needs no account to read,
and never stores what a woman looks up about safety, her rights, letters, budgets or her health.

> Hausla is a new, separate product. It grew out of the author's earlier prototype
> [5_EmpowHer](https://github.com/khurramrashidd/5_EmpowHer) (Flask, on Render), which stays online as it is.
> Hausla keeps every idea from it and rebuilds each one with checked facts, real accounts and moderation.

![Home](docs/screenshots/home.png)

---

## Features

**Help now**
- **Safety and help now**: every free helpline (112, 181, NCW 14490 and its WhatsApp, CHILDLINE 1098, cyber crime
  1930, Tele-MANAS 14416, legal aid 15100, Elderline 14567) with tap-to-call, ordered for the reader's age; a safety
  plan, warning signs of abuse, how to help a friend, safe travel and self-defence. A red **Quick exit** button is
  pinned to the top of every page and replaces Hausla with a weather search in one tap.
- **Know your rights**: 13 plain-language guides (violence at home, dowry, workplace harassment, police and Zero FIR,
  stalking and assault, maternity, equal pay, property and inheritance, marriage and maintenance, online abuse, girls
  under 18, older women, free legal aid). Updated for the **Bharatiya Nyaya Sanhita** (it replaced the IPC on 1 July 2024)
  and the **labour codes** (in force since 21 November 2025). Ask in your own words and the AI explains, using the
  checked guides as its notes.
- **Letters and complaints**: an FIR request, cyber crime complaint, POSH complaint, domestic violence application,
  maintenance (BNSS 144), unequal pay, maternity leave notice or RTI. Edit it, then download a PDF (Hindi and Urdu
  print correctly) or text.
- **Digital safety**: step-by-step help for threats to share photos, deepfakes, stalking, hacked accounts, fraud and
  bullying (24-hour takedowns, StopNCII, cybercrime.gov.in), plus a privacy checkup.

**Grow**
- **Schemes for women**: 19 government schemes matched to age and situation (student, job, business, SHG, pregnant,
  daughter, low income, widow, senior, violence), each with benefit, who can get it, how to apply and the official
  link. Closed and only-announced schemes are labelled.
- **Jobs and skills**: free skill platforms, a resume coach with PDF, interview practice with feedback (STAR method),
  career restart after a break, a maternity leave calculator (26 weeks, the 80-day rule, 12 weeks for adoption), the
  **pay gap** from official PLFS 2025 data, and **pay negotiation practice** where the AI plays HR.
- **Money skills**: budget, savings goal, Sukanya Samriddhi calculator, loan EMI check, money quiz, scam warnings and a
  **self-help group corner**.
- **Business and loans**: a moderated **directory of women-led businesses**, an idea generator, a one-page business
  plan helper, and loans made for women (Mudra, Stand-Up India, DAY-NRLM and more).

**Community** (Google sign-in)
- **Mentors**: women apply with a LinkedIn or work profile; the admin checks each one before she appears. Request a
  mentor, chat inside Hausla, end any time. An **AI mentor** is there day and night.
- **Stories of courage**: share with or without your name; every story is checked before it appears; cheer others.
- **Workplace ratings**: anonymous 1-5 ratings on safety, fair pay, maternity support and respect; written comments
  appear only after a check, and names of people are refused.

**Wellbeing and more**
- **Health and wellness**: periods, anaemia, pregnancy, mind, screening and menopause, a **private period tracker**
  that stays in the browser, and free care (PM-JAY covers everyone aged 70 and over).
- **Women who led**, **Impact and SDGs**, **My account and data** (download or delete everything), **Feedback**,
  **About and privacy**, and an **Admin** page for khurramrashid0786@gmail.com.
- **Large text** (A, A+, A++), **read aloud** in all three languages, and right-to-left layout for Urdu.
- An **MCP server** with 11 tools for Claude Desktop, VS Code or Cursor.

## Made for ages 13 to 100

| | Girls 13-17 | Women 18-59 | Women 60 and over |
|---|---|---|---|
| Helplines first | 112, then CHILDLINE 1098 | 112, 181, NCW | 112, 181, Elderline 14567 |
| Rights guides | Girls' guide first; adult-only guides hidden | All | Older women's guide first |
| Mentors | Only mentors who chose to mentor teens; a parent or guardian must agree; phone numbers, emails and links are blocked both ways | Any verified mentor | Any verified mentor |
| Posting | Stories always without a name; no business listings or workplace ratings | Everything | Everything |
| Pages | Pocket-money budget, first-job interviews, no maternity or loan tools | Everything | Large-text reminder, Elderline, PM-JAY 70+ |

The age group is chosen in the sidebar (or the profile). Hausla stores only the group, never a date of birth.

## UN Sustainable Development Goals

| Goal | How Hausla serves it |
|---|---|
| **SDG 5: Gender Equality** | Rights guides, safety plans, digital safety, letters and complaints, verified women mentors and stories that build confidence. Target 5.2 (end violence against women and girls), 5.5 (women's leadership), 5.b (technology for empowerment). |
| **SDG 8: Decent Work and Economic Growth** | Skill platforms, resume and interview coaching, maternity rights, the directory of women-led businesses, business plans and loans. Targets 8.3 (entrepreneurship and access to finance) and 8.5 (equal pay for work of equal value). |
| **SDG 10: Reduced Inequalities** | Free, in three languages, for every age, with large text and read-aloud; the scheme finder brings government help to women who did not know it existed. Target 10.2 (social and economic inclusion of all). |
| **SDG 16: Peace, Justice and Strong Institutions** | Helplines, police and court letters, free legal aid, anonymous workplace ratings and a moderated community. Targets 16.1 (reduce violence), 16.3 (access to justice) and 16.10 (access to information). |

## Safety and privacy

- **Reading needs no account.** Sign-in is only for mentors, posts and ratings.
- **Never stored:** AI questions, letters, the safety pages, budgets, savings goals and period dates. Budgets, goals and
  period dates are kept in the browser's own storage on that device and can be forgotten with one button.
- **Stored** (only for signed-in members, in Firestore under `apps/hausla/`): display name, age group, city, and what the
  member chooses to post. The email is never stored: each member is filed under a scrambled code made from it.
- **Crisis words** (English, Hindi, Urdu) in any question or story show Tele-MANAS 14416 and 112 at once instead of an
  AI reply, and flag the story for the admin.
- **Moderation:** mentors, businesses, stories and review comments are checked before they appear; anything reported by
  three people is hidden until the admin looks at it; the admin can block a member.
- **Limits:** 20 AI answers an hour for guests, 60 when signed in, 20 posts an hour, and a daily cap on keyed AI services.
- Firestore rules deny every browser; only the server (Admin SDK) can read or write.

## Facts and sources

Every number was checked against official sources on **21 December 2026**: helplines (MHA 112, WCD 181, NCW, CHILDLINE,
I4C 1930, Tele-MANAS, NALSA, Elderline), the Bharatiya Nyaya Sanhita and BNSS, the POSH Act and SHe-Box, the Code on
Social Security and Code on Wages (in force 21 November 2025), the IT Rules takedown timelines, small savings rates
(SSY and SCSS 8.2% for October-December 2026; Mahila Samman closed to new deposits since 31 March 2025), PMMVY, Mudra
(Shishu, Kishore, Tarun, Tarun Plus), Stand-Up India (extended to 31 March 2031), DAY-NRLM and Lakhpati Didi, PM-JAY,
and PLFS 2025 earnings (MoSPI). Each guide and scheme links to its official page. Hausla is not a lawyer or a doctor.

## The MCP server

```
python mcp_server.py            # stdio, for Claude Desktop, Claude Code, VS Code, Cursor
python mcp_server.py --http     # Streamable HTTP on http://127.0.0.1:8000/mcp
```

Tools (all read-only, offline, nothing stored): `helplines`, `list_rights`, `rights_guide`, `find_schemes`, `wage_gap`,
`maternity_leave`, `ssy_savings`, `loan_emi`, `safety_plan`, `digital_safety`, `letter_draft`.
Resources: `hausla://helplines`, `hausla://about`. Prompts: *Know my rights*, *Schemes for me*.
VS Code picks it up from `.vscode/mcp.json`.

Claude Desktop (`claude_desktop_config.json`):

```json
{"mcpServers": {"hausla": {"command": "C:\\path\\to\\Hausla\\.venv\\Scripts\\python.exe",
                           "args": ["C:\\path\\to\\Hausla\\mcp_server.py"]}}}
```

## Free services

| Service | Used for | Key |
|---|---|---|
| Pollinations | AI answers (first try) | none |
| Cloudflare Workers AI, Groq, Google Gemini, OpenRouter (`openrouter/free`) | AI answers (fallbacks, in this order) | optional, free tiers |
| Built-in answers | Every AI helper still answers when all AI is down | none |
| Firebase Firestore (shared `ibtidaasdg` project) | Members, mentors, posts | service account |
| Google sign-in (Streamlit `st.login`) | Accounts | OAuth client |
| Streamlit Community Cloud | Hosting | none |

## Project structure

```
app.py                  Streamlit entry: navigation, sidebar, header, footer
mcp_server.py           starts the MCP server
hausla/
  __init__.py           name, version, links, brand
  config.py             settings from environment or Streamlit secrets
  content.py            helplines, rights, schemes, guides (data/*.json) with age filters
  services.py           every rule: profiles, mentors (teen safety), businesses, stories, reviews, reports, moderation
  ai.py                 rights explainer, letters, resume, interviews, business, negotiation, AI mentor (+ built-in answers)
  llm.py                free AI chain: Pollinations, Cloudflare, Groq, Gemini, OpenRouter
  tools.py              pay gap, maternity plan, savings, SSY, EMI, budget
  store.py              Firestore (apps/hausla/...) or in-memory store
  ui.py, branding.py    Streamlit glue and Ibtidaa Tech look
  i18n.py               shared interface text in English, Hindi and Urdu
  components.py         read aloud, speech and the in-browser store (Streamlit components v2)
  pdf.py                letter and resume PDFs (Noto fonts, HarfBuzz shaping)
  guard.py              per-visitor limits and daily caps
  mcp_server.py         the MCP tools, resources and prompts
views/                  one file per page
data/                   checked content (helplines, rights, schemes, guides)
scripts/firebase_setup.py   writes the Streamlit secrets for the shared Firebase project
tests/                  pytest: content, rules, AI fallbacks, MCP, Firestore store, every page in 3 languages
```

## Run locally (Windows CMD)

```
cd Hausla
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
streamlit run app.py
```

Open http://localhost:8501. Without secrets it runs with the free AI, an in-memory store and sign-in off.
To test sign-in without Google on your own computer: `set HAUSLA_DEV_LOGIN=1` before `streamlit run app.py`
(never set it on Streamlit Cloud). Tests: `pytest -q`, lint: `ruff check .`

## Deploy (new repo + Streamlit Community Cloud)

See the step-by-step guide given with this release; in short:

1. Create the GitHub repo **Hausla** and push this folder.
2. **Google sign-in client:** Google Cloud Console → project **ibtidaasdg** → APIs & Services → Credentials. Open the
   OAuth 2.0 Client ID named *Web client (auto created by Google Service)* (Firebase made it when Google sign-in was
   turned on), or **Create credentials → OAuth client ID → Web application**. Under **Authorised redirect URIs** add
   `https://hausla.streamlit.app/oauth2callback` and `http://localhost:8501/oauth2callback`. Save, then copy the
   **Client ID** and **Client secret**.
3. `python scripts\firebase_setup.py --client-id <ID> --client-secret <SECRET>` writes `.streamlit/secrets.toml`
   (for your computer) and `firebase-setup/streamlit_cloud_secrets.toml` (for the cloud).
4. share.streamlit.io → **Create app** → repo `khurramrashidd/Hausla`, branch `main`, file `app.py`, URL `hausla`,
   Python 3.12 → **Advanced settings → Secrets**: paste `firebase-setup/streamlit_cloud_secrets.toml` → Deploy.

## Settings (secrets or environment)

| Name | Default | Meaning |
|---|---|---|
| `HAUSLA_ADMIN_EMAILS` | khurramrashid0786@gmail.com | comma-separated admin Google accounts |
| `[auth]` | none | Google sign-in for `st.login` (redirect_uri, cookie_secret, client_id, client_secret, server_metadata_url) |
| `[firebase]` or `FIREBASE_SERVICE_ACCOUNT` | none | service account for Firestore; without it data is kept in memory |
| `GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `CLOUDFLARE_ACCOUNT_ID` + `CLOUDFLARE_API_TOKEN`, `POLLINATIONS_API_KEY` | none | optional free AI keys |
| `HAUSLA_AI_PER_HOUR` / `HAUSLA_AI_PER_HOUR_SIGNED_IN` / `HAUSLA_POSTS_PER_HOUR` | 20 / 60 / 20 | limits per visitor |
| `HAUSLA_CLOUD_TEXT_PER_DAY` | 600 | daily cap on keyed AI calls for the whole app |
| `HAUSLA_AI_OFFLINE` | 0 | 1 = built-in answers only (tests) |

## Credits

Built by [Khurram Rashid](https://www.linkedin.com/in/khurramrashidd) for Ibtidaa Tech. Fonts: Noto (SIL Open Font
License). Pay data: PLFS 2025, Ministry of Statistics and Programme Implementation. Helplines and scheme details:
official Government of India websites linked in the app.

© 2026 Ibtidaa Tech · [ibtidaatech.com](https://ibtidaatech.com) · ibtidaatech@gmail.com

## Licence

© 2026 Ibtidaa Tech. All rights reserved. The code is here to read. To use, copy or change it, ask ibtidaatech@gmail.com
first. Parts made by others keep their own licences. See [LICENSE](LICENSE).
