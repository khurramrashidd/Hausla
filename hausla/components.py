"""Three tiny browser components (Streamlit components v2, no extra packages):

- live speech recognition for questions (Chrome / Edge only; uses the browser's speech service)
- read aloud (speechSynthesis; works in all modern browsers, free and offline)
- device store (localStorage): period, budget and savings notes stay in this browser and
  are never sent to Hausla's database

Text is passed as data and used only through textContent / speech APIs,
never inserted as HTML."""

from __future__ import annotations

import json

import streamlit as st

_CSS = """
.jg-btn { font: inherit; font-size: .875rem; padding: .5rem .9rem; border-radius: .5rem; cursor: pointer;
  width: 100%; min-height: 2.5rem; border: 1px solid var(--st-border-color, #d5dae3);
  background: var(--st-background-color, #ffffff); color: var(--st-text-color, #14231f); }
.jg-btn:hover { border-color: var(--st-primary-color, #0f4784); }
.jg-btn.on { background: #e5487b; color: #fff; border-color: #e5487b; }
.jg-btn:disabled { opacity: .55; cursor: not-allowed; }
.jg-live { margin-top: .5rem; font-size: .9rem; color: var(--st-text-color, #14231f); min-height: 1.2rem; }
"""

_SPEECH_JS = """
export default function(component) {
  const { data, setTriggerValue, parentElement } = component;
  parentElement.querySelectorAll('div.jg-speech').forEach(e => e.remove());
  const d = data || {};
  const root = document.createElement('div');
  root.className = 'jg-speech';
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'jg-btn'; btn.textContent = d.start || 'Start';
  const out = document.createElement('div'); out.className = 'jg-live';
  root.append(btn, out); parentElement.appendChild(root);
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { btn.disabled = true; out.textContent = d.unsupported || 'Not supported in this browser.'; return () => root.remove(); }
  let rec = null; let finalText = '';
  btn.onclick = () => {
    if (rec) { rec.stop(); return; }
    rec = new SR(); rec.lang = d.lang || 'en-IN'; rec.interimResults = true; rec.continuous = true;
    finalText = '';
    rec.onresult = (e) => {
      let interim = '';
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const r = e.results[i];
        if (r.isFinal) { finalText += r[0].transcript + ' '; } else { interim += r[0].transcript; }
      }
      out.textContent = (finalText + interim).trim();
    };
    rec.onerror = (e) => { out.textContent = (d.error || 'Error:') + ' ' + e.error; };
    rec.onend = () => {
      btn.textContent = d.start || 'Start'; btn.classList.remove('on');
      const t = (finalText.trim() || '').slice(0, 600); rec = null;
      if (t) { setTriggerValue('transcript', t); }
    };
    rec.start(); btn.textContent = d.stop || 'Stop'; btn.classList.add('on'); out.textContent = d.listening || '...';
  };
  return () => { if (rec) { try { rec.abort(); } catch (e) {} } root.remove(); };
}
"""

_SPEAK_JS = """
export default function(component) {
  const { data, parentElement } = component;
  parentElement.querySelectorAll('button.jg-btn').forEach(e => e.remove());
  const d = data || {};
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'jg-btn'; btn.textContent = d.label || 'Read aloud';
  parentElement.appendChild(btn);
  btn.onclick = () => {
    if (!('speechSynthesis' in window)) { btn.textContent = d.unsupported || 'Not supported'; btn.disabled = true; return; }
    const synth = window.speechSynthesis;
    if (synth.speaking) { synth.cancel(); btn.textContent = d.label || 'Read aloud'; return; }
    const u = new SpeechSynthesisUtterance(String(d.text || ''));
    u.lang = d.lang || 'en-IN'; u.rate = 0.95;
    const prefix = u.lang.slice(0, 2).toLowerCase();
    const voices = synth.getVoices();
    const voice = voices.find(v => (v.lang || '').toLowerCase().startsWith(prefix));
    if (voice) { u.voice = voice; }
    else if (voices.length && prefix !== 'en' && d.novoice) {
      btn.textContent = d.novoice; setTimeout(() => { btn.textContent = d.label || 'Read aloud'; }, 3500); return;
    }
    u.onend = () => { btn.textContent = d.label || 'Read aloud'; };
    btn.textContent = d.stop || 'Stop';
    synth.speak(u);
  };
  return () => btn.remove();
}
"""

_STORE_JS = """
export default function(component) {
  const { data, setStateValue } = component;
  const d = data || {};
  const key = String(d.key || 'hausla.data');
  window.__hauslaStore = window.__hauslaStore || {applied: {}, sent: {}};
  const box = window.__hauslaStore;
  let ok = true;
  try {
    if (d.save !== null && d.save !== undefined && box.applied[key] !== d.nonce) {
      if (d.save === '') { localStorage.removeItem(key); } else { localStorage.setItem(key, String(d.save)); }
      box.applied[key] = d.nonce;
    }
  } catch (e) { ok = false; }
  let value = '';
  try { value = localStorage.getItem(key) || ''; } catch (e) { ok = false; }
  const out = JSON.stringify({value: value, ok: ok});
  if (box.sent[key] !== out) { box.sent[key] = out; setStateValue('value', out); }
  return () => {};
}
"""

try:
    _store = st.components.v2.component("hausla.device_store", js=_STORE_JS)
except Exception:  # noqa: BLE001
    _store = None

try:
    _speech = st.components.v2.component("hausla.live_speech", css=_CSS, js=_SPEECH_JS)
    _speak = st.components.v2.component("hausla.read_aloud", css=_CSS, js=_SPEAK_JS)
except Exception:  # noqa: BLE001 - very old Streamlit without components v2
    _speech = _speak = None


def live_speech(lang: str, labels: dict, key: str = "live_speech") -> str | None:
    """Returns the final transcript once, right after the user stops speaking."""
    if _speech is None:
        st.caption(labels.get("unsupported", ""))
        return None
    result = _speech(data={"lang": lang, **labels}, key=key, on_transcript_change=lambda: None)
    return getattr(result, "transcript", None) if result is not None else None


def read_aloud(text: str, lang: str, label: str, stop: str, key: str, novoice: str = "") -> None:
    if _speak is None or not text:
        return
    _speak(data={"text": text[:4000], "lang": lang, "label": label, "stop": stop, "novoice": novoice}, key=key)


def device_data(name: str, default):
    """Read a small JSON value kept in this browser's localStorage (never sent to Hausla's database).
    Returns (value, loaded). Right after a save the new value is returned at once."""
    ss = st.session_state
    pend = ss.get(f"_ds_pend_{name}")
    if _store is None:
        return (json.loads(pend[1]) if pend and pend[1] else default), False
    res = _store(data={"key": f"hausla.{name}", "save": pend[1] if pend else None, "nonce": pend[0] if pend else 0},
                 key=f"ds_{name}", on_value_change=lambda: None)
    if pend:
        return (json.loads(pend[1]) if pend[1] else default), True
    raw = getattr(res, "value", None) if res is not None else None
    if not raw:
        return default, False
    try:
        box = json.loads(raw)
        value = json.loads(box["value"]) if box.get("value") else default
    except (ValueError, TypeError, KeyError):
        return default, True
    return (value if isinstance(value, type(default)) else default), True


def device_save(name: str, value) -> None:
    """Save (or with value None, forget) a JSON value in this browser only."""
    ss = st.session_state
    nonce = int(ss.get(f"_ds_pend_{name}", (0, ""))[0]) + 1
    ss[f"_ds_pend_{name}"] = (nonce, "" if value is None else json.dumps(value, ensure_ascii=False))
