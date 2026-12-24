# Changelog

## Test setup only - 24 December 2026 (app version stays 1.0.0)

- The tests now ignore `.streamlit/secrets.toml` and can no longer reach the real Firebase project.
- `scripts/clean_test_data.py` finds and removes rows that older test runs may have saved there.

## 1.0.0 - 21 December 2026

First release of Hausla: Women Rise Hub, a new Ibtidaa Tech product on Streamlit Community Cloud.

- Safety and help now: age-ordered helplines with tap-to-call, safety plan, warning signs, help a friend, safe travel,
  self-defence, and a Quick exit button pinned to every page.
- Know your rights: 13 guides updated for the Bharatiya Nyaya Sanhita, BNSS and the labour codes; AI explainer with
  built-in fallback.
- Letters and complaints: 8 letter types with PDF (Hindi and Urdu shaping) and text download.
- Digital safety: 6 problem guides, StopNCII and cyber crime links, privacy checkup.
- Schemes for women: 19 checked schemes matched to age group and 10 situations, with status labels.
- Jobs and skills: platforms, resume coach, interview practice, career restart, maternity leave calculator, PLFS 2025
  pay gap and AI pay negotiation practice.
- Money skills: budget and savings goal kept in the browser, SSY calculator, EMI check, quiz, scams, SHG corner.
- Business and loans: moderated women-led business directory, idea generator, business plan helper, loans.
- Mentors (verified by LinkedIn or work profile and admin approval), stories of courage, anonymous workplace ratings.
- Teen safety (13-17): teen-approved mentors only, guardian confirmation, contact details blocked, anonymous stories.
- Health and wellness with a private period tracker; Women who led; Impact and SDGs; My account (download, delete).
- Google sign-in (st.login), shared ibtidaasdg Firestore under apps/hausla, admin page, reports and blocking.
- English, Hindi and Urdu (right to left), large text, read aloud.
- Free AI chain: Pollinations, Cloudflare, Groq, Gemini, OpenRouter, then built-in answers.
- MCP server with 11 tools, 2 resources and 2 prompts.
