# Text-to-speech: turns the medicine explanation into audio, with a speed control.

import io
import re
import json
import base64
from concurrent.futures import ThreadPoolExecutor
import streamlit as st
from gtts import gTTS

LANG_CODES = {
    "English": "en", "Hindi": "hi", "Bengali": "bn",
    "Kannada": "kn", "Tamil": "ta", "Telugu": "te",
}

# Short forms on prescriptions, spoken in full
ABBREVIATIONS = [
    (r"\bsyp\b\.?", "Syrup"),
    (r"\btab\b\.?", "Tablet"),
    (r"\bcap\b\.?", "Capsule"),
    (r"\binj\b\.?", "Injection"),
    (r"\bsusp\b\.?", "Suspension"),
    (r"\boint\b\.?", "Ointment"),
]

# Fixed safety line, the same in every language (not written by the AI)
KEEP_AWAY = {
    "English": "Keep all medicines out of the reach of children.",
    "Hindi": "सभी दवाइयाँ बच्चों की पहुँच से दूर रखें।",
    "Bengali": "সব ওষুধ শিশুদের নাগালের বাইরে রাখুন।",
    "Kannada": "ಎಲ್ಲಾ ಔಷಧಿಗಳನ್ನು ಮಕ್ಕಳ ಕೈಗೆ ಎಟುಕದಂತೆ ಇಡಿ.",
    "Tamil": "எல்லா மருந்துகளையும் குழந்தைகளுக்கு எட்டாத இடத்தில் வைக்கவும்.",
    "Telugu": "అన్ని మందులను పిల్లలకు అందని చోట ఉంచండి.",
}


def expand_abbreviations(text):
    for pattern, full in ABBREVIATIONS:
        text = re.sub(pattern, full, text, flags=re.IGNORECASE)
    return text


def end_sentence(text, lang_code):
    """Makes sure a sentence ends with proper punctuation so the voice pauses."""
    text = (text or "").strip()
    if not text:
        return ""
    if text[-1] in ".!?।॥":
        return text
    return text + ("।" if lang_code in ("hi", "bn") else ".")


def build_spoken_text(medicines, T, language):
    code = LANG_CODES[language]
    parts = []
    for m in medicines:
        name = expand_abbreviations(f"{m.get('name', '')} {m.get('dose', '')}".strip())
        timing = T.get(m.get("timing"), "")
        times = T["times"].format(n=m.get("times_per_day", ""))
        days = T["days"].format(n=m.get("duration_days", ""))
        sentences = [
            end_sentence(name, code),
            end_sentence(f"{times}, {timing}, {days}", code),
            end_sentence(m.get("purpose"), code),
            end_sentence(m.get("simple_explanation"), code),
            end_sentence(m.get("common_warnings"), code),
        ]
        parts.append(" ".join(s for s in sentences if s))
    parts.append(end_sentence(KEEP_AWAY[language], code))
    parts.append(end_sentence(T["disclaimer"], code))
    return "\n".join(parts)


def split_for_speech(text, max_len=90):
    """Cuts text at sentence ends so a sentence is never split in the middle."""
    pieces = []
    for sentence in re.split(r"(?<=[.!?।॥])\s+|\n+", text):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(sentence) <= max_len:
            pieces.append(sentence)
            continue
        # Very long sentence: cut at commas, never in the middle of a phrase
        current = ""
        for part in re.split(r"(?<=[,;:])\s+", sentence):
            if current and len(current) + len(part) + 1 > max_len:
                pieces.append(current)
                current = part
            else:
                current = (current + " " + part).strip()
        if current:
            pieces.append(current)
    return pieces


def _speak_piece(args):
    piece, lang_code = args
    buf = io.BytesIO()
    gTTS(text=piece, lang=lang_code).write_to_fp(buf)
    return buf.getvalue()


@st.cache_data(show_spinner=False)
def speak(text, lang_code):
    """Returns MP3 audio bytes, one clip per sentence, joined in order."""
    pieces = split_for_speech(text)
    with ThreadPoolExecutor(max_workers=4) as pool:
        clips = list(pool.map(_speak_piece, [(p, lang_code) for p in pieces]))
    return b"".join(clips)


PLAYER_TEMPLATE = """
<div style="font-family:-apple-system,Helvetica,Arial,sans-serif;">
  <audio id="a" controls style="width:100%;" src="data:audio/mp3;base64,__AUDIO__"></audio>
  <div style="margin-top:8px;">
    <span id="lbl" style="margin-right:8px;font-size:14px;color:#888;"></span>
    <button class="sp" data-r="1">1x</button>
    <button class="sp" data-r="1.5">1.5x</button>
    <button class="sp" data-r="2">2x</button>
  </div>
</div>
<script>
const a = document.getElementById("a");
document.getElementById("lbl").textContent = __SPEEDLABEL__;
const btns = document.querySelectorAll(".sp");
let current = 1;
btns.forEach(b => {
  b.style.cssText = "padding:6px 14px;margin-right:6px;font-size:14px;border-radius:8px;border:1px solid #888;cursor:pointer;";
});
function setRate(r) {
  current = r;
  a.playbackRate = r;
  btns.forEach(b => {
    const on = parseFloat(b.dataset.r) === r;
    b.style.background = on ? "#ff4b4b" : "#f0f0f0";
    b.style.color = on ? "#fff" : "#000";
    b.style.fontWeight = on ? "bold" : "normal";
  });
}
btns.forEach(b => { b.onclick = () => setRate(parseFloat(b.dataset.r)); });
a.addEventListener("play", () => { a.playbackRate = current; });
a.addEventListener("loadedmetadata", () => { a.playbackRate = current; });
setRate(1);
</script>
"""


def player_html(audio_bytes, speed_label):
    b64 = base64.b64encode(audio_bytes).decode()
    label = json.dumps(speed_label, ensure_ascii=False)
    return PLAYER_TEMPLATE.replace("__AUDIO__", b64).replace("__SPEEDLABEL__", label)


TTS_LABELS = {
    "English": {
        "title": "Listen to the explanation", "speed": "Speed",
        "error": "Voice is not available right now. You can still read the text above.",
    },
    "Hindi": {
        "title": "आवाज़ में सुनें", "speed": "गति",
        "error": "अभी आवाज़ उपलब्ध नहीं है। आप ऊपर लिखा पढ़ सकते हैं।",
    },
    "Bengali": {
        "title": "শুনুন", "speed": "গতি",
        "error": "এখন শব্দ পাওয়া যাচ্ছে না। আপনি উপরের লেখা পড়তে পারেন।",
    },
    "Kannada": {
        "title": "ಕೇಳಿ", "speed": "ವೇಗ",
        "error": "ಈಗ ಧ್ವನಿ ಲಭ್ಯವಿಲ್ಲ. ನೀವು ಮೇಲಿನ ಬರಹವನ್ನು ಓದಬಹುದು.",
    },
    "Tamil": {
        "title": "கேளுங்கள்", "speed": "வேகம்",
        "error": "இப்போது குரல் கிடைக்கவில்லை. மேலே உள்ளதைப் படிக்கலாம்.",
    },
    "Telugu": {
        "title": "వినండి", "speed": "వేగం",
        "error": "ప్రస్తుతం వాయిస్ అందుబాటులో లేదు. పైన ఉన్నది చదవవచ్చు.",
    },
}