import streamlit as st

from hausla import config, services, store, ui

t, L = ui.t, ui.L
db = ui.db()

if not ui.is_admin():
    st.error(t("err_not_allowed"))
    st.stop()

st.markdown(f"## {t('nav_admin')}")
kind = "Firestore (apps/" + config.FIRESTORE_APP + ")" if isinstance(db, store.FirestoreStore) else t("memory_store")
st.caption(f"{t('storage')}: {kind}" + (f" · {store.db_error()}" if store.db_error() else ""))
q = services.queues(db)
ui.stats([(k, len(v)) for k, v in q.items()])


def act(coll: str, item_id: str, key: str, actions=("approve", "reject")) -> None:
    cols = st.columns(len(actions))
    labels = {"approve": L("Approve", "स्वीकार", "منظور"), "reject": L("Reject", "अस्वीकार", "نامنظور"), "hide": L("Hide", "छुपाएँ", "چھپائیں"),
              "unhide": L("Show again", "फिर दिखाएँ", "دوبارہ دکھائیں")}
    for c, a in zip(cols, actions, strict=False):
        if c.button(labels[a], key=f"{a}_{key}", type="primary" if a == "approve" else "secondary"):
            services.moderate(db, coll, item_id, a)
            st.rerun()


tabs = st.tabs([L("Mentors", "मेंटर", "مینٹرز"), L("Businesses", "व्यवसाय", "کاروبار"), L("Stories", "कहानियाँ", "کہانیاں"),
                L("Review comments", "समीक्षा टिप्पणियाँ", "ریویو تبصرے"), L("Reports", "रिपोर्ट", "رپورٹس"),
                L("Feedback", "राय", "رائے"), L("Members", "सदस्य", "اراکین")])
with tabs[0]:
    for m in q["mentors"]:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(m['name'])}** · {m['field']} · {m.get('role', '')} · {m.get('years', 0)}y · "
                        f"{'teens' if m.get('teens') else 'adults only'}")
            st.write(m["about"])
            st.link_button(L("Check profile", "प्रोफ़ाइल जाँचें", "پروفائل جانچیں"), m["link"], icon=":material/open_in_new:")
            act("mentors", m["id"], f"m_{m['id']}")
with tabs[1]:
    for b in q["businesses"]:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(b['name'])}** · {b['cat']} · {b.get('city', '')} · {ui.esc(b['owner'])}")
            st.write(b["about"])
            st.caption(f"{b.get('contact', '')} {b.get('site', '')}")
            act("businesses", b["id"], f"b_{b['id']}")
with tabs[2]:
    for s in sorted(q["stories"], key=lambda s: not s.get("flagged")):
        with st.container(border=True):
            if s.get("flagged"):
                st.error(L("Crisis words found. The writer was shown 14416 and 112.", "संकट वाले शब्द मिले। लेखिका को 14416 और 112 दिखाए गए।",
                           "بحران کے الفاظ ملے۔ لکھنے والی کو 14416 اور 112 دکھائے گئے۔"))
            st.markdown(f"**{ui.esc(s['title'])}** · {s['cat']} · {s.get('by') or 'anonymous'} · {s['band']}")
            st.write(s["body"])
            act("stories", s["id"], f"s_{s['id']}")
with tabs[3]:
    for r in q["comments"]:
        with st.container(border=True):
            st.markdown(f"**{ui.esc(r['company'])}** · {r.get('role', '')} · {r.get('city', '')}")
            st.write(r["text"])
            act("reviews", r["id"], f"r_{r['id']}")
with tabs[4]:
    for rep in q["reports"]:
        item = db.get(rep["target"], rep["item"]) or {}
        with st.container(border=True):
            st.markdown(f"**{rep['coll']}** · {rep.get('reason') or '-'} · {rep.get('created', '')[:16]}")
            st.write(item.get("text") or item.get("body") or item.get("about") or item.get("name") or "(gone)")
            if rep["target"] == "messages" and item.get("ms"):
                with st.expander(L("Whole conversation", "पूरी बातचीत", "پوری گفتگو")):
                    for msg in services.messages(db, "", item["ms"], admin=True):
                        st.caption(f"{msg['name']}: {msg['text']}")
                    ms = db.get("mentorships", item["ms"]) or {}
                    for who in (ms.get("mentor"), ms.get("mentee")):
                        if who and st.button(L("Block", "ब्लॉक", "بلاک") + f" {who[:8]}", key=f"blk_{rep['id']}_{who}"):
                            services.block_user(db, who)
                            st.rerun()
            if item:
                act(rep["target"], rep["item"], f"rep_{rep['id']}", ("hide", "unhide"))
            if st.button(L("Close report", "रिपोर्ट बंद करें", "رپورٹ بند کریں"), key=f"cl_{rep['id']}"):
                services.close_item(db, "reports", rep["id"])
                st.rerun()
with tabs[5]:
    for f in q["feedback"]:
        with st.container(border=True):
            st.markdown(f"{'★' * int(f.get('rating') or 0)} · {f.get('lang', '')} · {f.get('created', '')[:10]}")
            st.write(f["text"])
            if st.button(L("Done", "हो गया", "ہو گیا"), key=f"fb_{f['id']}"):
                services.close_item(db, "feedback", f["id"])
                st.rerun()
with tabs[6]:
    users = db.all("users")
    st.caption(L(f"{len(users)} members", f"{len(users)} सदस्य", f"{len(users)} اراکین"))
    for u in users[:200]:
        c1, c2 = st.columns([4, 1])
        c1.markdown(f"{ui.esc(u['name'])} · {u['band']} · {u.get('city', '')} · `{u['id'][:8]}`" + (" · **blocked**" if u.get("blocked") else ""))
        if c2.button(L("Unblock", "अनब्लॉक", "ان بلاک") if u.get("blocked") else L("Block", "ब्लॉक", "بلاک"), key=f"ub_{u['id']}"):
            services.block_user(db, u["id"], not u.get("blocked"))
            st.rerun()
