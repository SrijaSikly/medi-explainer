import os
import json
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from lab_rules import check_value
from lab_labels import LAB_LABELS
from schedule import build_schedule, to_12h, SCHEDULE_LABELS
from reminders import make_ics, REMINDER_LABELS
import streamlit.components.v1 as components
from tts import speak, build_spoken_text, player_html, LANG_CODES, TTS_LABELS, KEEP_AWAY
from polish import fix_orientation, report_status, POLISH_LABELS

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# If the first model is busy, the app tries the next one
MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.8-flash"]

# Screen text in every language. {n} is replaced by a number later.
LABELS = {
    "English": {
        "caption": "Understand your prescription or lab report in your own language.",
        "upload": "Upload a photo of the document",
        "button": "Explain it to me",
        "spinner": "Reading your document...",
        "error": "Sorry, I couldn't read that. Try a clearer photo or try again.",
        "medicines": "Your medicines",
        "take": "How to take",
        "times": "{n} time(s) a day",
        "days": "for {n} days",
        "purpose": "What it's for",
        "before_food": "before food",
        "after_food": "after food",
        "any_time": "any time",
        "none": "I couldn't find any medicines in this photo.",
        "unclear": "I couldn't read these parts clearly. Please ask your pharmacist:",
        "disclaimer": "This is for understanding only, not medical advice. Always follow your doctor's instructions.",
    },
    "Hindi": {
        "caption": "अपना प्रिस्क्रिप्शन या लैब रिपोर्ट अपनी भाषा में समझें।",
        "upload": "दस्तावेज़ की फ़ोटो अपलोड करें",
        "button": "मुझे समझाइए",
        "spinner": "आपका दस्तावेज़ पढ़ा जा रहा है...",
        "error": "माफ़ कीजिए, मैं इसे पढ़ नहीं सका। कृपया साफ़ फ़ोटो लें या दोबारा कोशिश करें।",
        "medicines": "आपकी दवाइयाँ",
        "take": "कैसे लें",
        "times": "दिन में {n} बार",
        "days": "{n} दिनों तक",
        "purpose": "यह किसलिए है",
        "before_food": "खाने से पहले",
        "after_food": "खाने के बाद",
        "any_time": "किसी भी समय",
        "none": "इस फ़ोटो में कोई दवा नहीं मिली।",
        "unclear": "ये हिस्से साफ़ नहीं पढ़े जा सके। कृपया अपने फ़ार्मासिस्ट से पूछें:",
        "disclaimer": "यह केवल समझने के लिए है, चिकित्सा सलाह नहीं। हमेशा अपने डॉक्टर की सलाह मानें।",
    },
    "Bengali": {
        "caption": "আপনার প্রেসক্রিপশন বা ল্যাব রিপোর্ট নিজের ভাষায় বুঝুন।",
        "upload": "নথির একটি ছবি আপলোড করুন",
        "button": "আমাকে বুঝিয়ে দিন",
        "spinner": "আপনার নথি পড়া হচ্ছে...",
        "error": "দুঃখিত, আমি এটি পড়তে পারিনি। আরও স্পষ্ট ছবি তুলুন বা আবার চেষ্টা করুন।",
        "medicines": "আপনার ওষুধ",
        "take": "কীভাবে খাবেন",
        "times": "দিনে {n} বার",
        "days": "{n} দিন ধরে",
        "purpose": "এটি কীসের জন্য",
        "before_food": "খাওয়ার আগে",
        "after_food": "খাওয়ার পরে",
        "any_time": "যেকোনো সময়",
        "none": "এই ছবিতে কোনো ওষুধ পাওয়া যায়নি।",
        "unclear": "এই অংশগুলো স্পষ্ট পড়া যায়নি। অনুগ্রহ করে আপনার ফার্মাসিস্টকে জিজ্ঞাসা করুন:",
        "disclaimer": "এটি শুধু বোঝার জন্য, চিকিৎসা পরামর্শ নয়। সবসময় আপনার ডাক্তারের নির্দেশ মেনে চলুন।",
    },
    "Kannada": {
        "caption": "ನಿಮ್ಮ ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್ ಅಥವಾ ಲ್ಯಾಬ್ ವರದಿಯನ್ನು ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ.",
        "upload": "ದಾಖಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        "button": "ನನಗೆ ವಿವರಿಸಿ",
        "spinner": "ನಿಮ್ಮ ದಾಖಲೆಯನ್ನು ಓದಲಾಗುತ್ತಿದೆ...",
        "error": "ಕ್ಷಮಿಸಿ, ನನಗೆ ಇದನ್ನು ಓದಲು ಆಗಲಿಲ್ಲ. ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ಬಳಸಿ ಅಥವಾ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "medicines": "ನಿಮ್ಮ ಔಷಧಿಗಳು",
        "take": "ಹೇಗೆ ತೆಗೆದುಕೊಳ್ಳಬೇಕು",
        "times": "ದಿನಕ್ಕೆ {n} ಬಾರಿ",
        "days": "{n} ದಿನಗಳವರೆಗೆ",
        "purpose": "ಇದು ಯಾವುದಕ್ಕಾಗಿ",
        "before_food": "ಊಟಕ್ಕೆ ಮೊದಲು",
        "after_food": "ಊಟದ ನಂತರ",
        "any_time": "ಯಾವುದೇ ಸಮಯದಲ್ಲಿ",
        "none": "ಈ ಫೋಟೋದಲ್ಲಿ ಯಾವುದೇ ಔಷಧಿ ಕಂಡುಬಂದಿಲ್ಲ.",
        "unclear": "ಈ ಭಾಗಗಳನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಓದಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ಔಷಧಿ ಅಂಗಡಿಯವರನ್ನು ಕೇಳಿ:",
        "disclaimer": "ಇದು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಮಾತ್ರ, ವೈದ್ಯಕೀಯ ಸಲಹೆಯಲ್ಲ. ಯಾವಾಗಲೂ ನಿಮ್ಮ ವೈದ್ಯರ ಸೂಚನೆಯನ್ನು ಪಾಲಿಸಿ.",
    },
    "Tamil": {
        "caption": "உங்கள் மருந்துச் சீட்டு அல்லது ஆய்வக அறிக்கையை உங்கள் மொழியில் புரிந்துகொள்ளுங்கள்.",
        "upload": "ஆவணத்தின் புகைப்படத்தைப் பதிவேற்றவும்",
        "button": "எனக்கு விளக்குங்கள்",
        "spinner": "உங்கள் ஆவணம் படிக்கப்படுகிறது...",
        "error": "மன்னிக்கவும், இதைப் படிக்க முடியவில்லை. தெளிவான புகைப்படத்தை எடுக்கவும் அல்லது மீண்டும் முயற்சிக்கவும்.",
        "medicines": "உங்கள் மருந்துகள்",
        "take": "எப்படி எடுத்துக்கொள்வது",
        "times": "ஒரு நாளைக்கு {n} முறை",
        "days": "{n} நாட்களுக்கு",
        "purpose": "இது எதற்காக",
        "before_food": "சாப்பிடுவதற்கு முன்",
        "after_food": "சாப்பிட்ட பிறகு",
        "any_time": "எந்த நேரத்திலும்",
        "none": "இந்தப் புகைப்படத்தில் மருந்துகள் எதுவும் கிடைக்கவில்லை.",
        "unclear": "இந்தப் பகுதிகளைத் தெளிவாகப் படிக்க முடியவில்லை. உங்கள் மருந்தாளரிடம் கேளுங்கள்:",
        "disclaimer": "இது புரிந்துகொள்வதற்கு மட்டுமே, மருத்துவ ஆலோசனை அல்ல. எப்போதும் உங்கள் மருத்துவரின் அறிவுரையைப் பின்பற்றுங்கள்.",
    },
    "Telugu": {
        "caption": "మీ ప్రిస్క్రిప్షన్ లేదా ల్యాబ్ రిపోర్ట్‌ను మీ భాషలో అర్థం చేసుకోండి.",
        "upload": "పత్రం ఫోటోను అప్‌లోడ్ చేయండి",
        "button": "నాకు వివరించండి",
        "spinner": "మీ పత్రాన్ని చదువుతున్నాం...",
        "error": "క్షమించండి, దీన్ని చదవలేకపోయాను. స్పష్టమైన ఫోటో తీయండి లేదా మళ్లీ ప్రయత్నించండి.",
        "medicines": "మీ మందులు",
        "take": "ఎలా వేసుకోవాలి",
        "times": "రోజుకు {n} సార్లు",
        "days": "{n} రోజుల పాటు",
        "purpose": "ఇది దేనికి",
        "before_food": "భోజనానికి ముందు",
        "after_food": "భోజనం తర్వాత",
        "any_time": "ఎప్పుడైనా",
        "none": "ఈ ఫోటోలో ఏ మందులూ కనిపించలేదు.",
        "unclear": "ఈ భాగాలు స్పష్టంగా చదవలేకపోయాను. దయచేసి మీ ఫార్మసిస్ట్‌ను అడగండి:",
        "disclaimer": "ఇది అర్థం చేసుకోవడానికి మాత్రమే, వైద్య సలహా కాదు. ఎల్లప్పుడూ మీ డాక్టర్ సూచనలను పాటించండి.",
    },
}
BEDTIME = {
    "English": "at bedtime", "Hindi": "सोने से पहले", "Bengali": "ঘুমানোর আগে",
    "Kannada": "ಮಲಗುವ ಮೊದಲು", "Tamil": "தூங்கும் முன்", "Telugu": "నిద్రపోయే ముందు",
}
for _lang, _text in BEDTIME.items():
    LABELS[_lang]["bedtime"] = _text
PROMPT = """You are helping a patient understand a medical document.
The document may be a prescription, a lab report, or both.
Read the image and reply with ONLY valid JSON in exactly this shape:
{
  "medicines": [
    {
      "name": "",
      "dose": "",
      "times_per_day": 0,
      "timing": "any_time",
      "duration_days": 0,
      "purpose": "",
      "simple_explanation": "",
      "common_warnings": ""
    }
  ],
  "lab_tests": [
    {
      "test_key": "other",
      "test_name": "",
      "value": 0,
      "unit": "",
      "report_range": "",
      "what_it_measures": ""
    }
  ],
  "unclear_parts": [],
  "document_kind": "prescription",
  "photo_quality": "clear"
}
Rules:
- Keep all JSON keys in English exactly as shown.
- "timing" must be exactly one of: "before_food", "after_food", "any_time", "bedtime".
- Use "bedtime" only if the prescription says bedtime, HS, or at night. Use "before_food" or "after_food" only if the prescription clearly says so. If food is not mentioned, use "any_time". Never assume.
- Only write instructions that are actually on the document. Do not add timing or food instructions that are not written.
- "test_key" must be exactly one of: hemoglobin, wbc, platelets, glucose_fasting, hba1c, total_cholesterol, ldl, hdl, triglycerides, creatinine, tsh. Use "other" for any test not in this list.
- For lab tests, "value" must be the number exactly as printed on the report. Do not convert units. "report_range" is the normal range printed on the report, as text (leave empty if none is printed).
- "test_name" is the test name as printed on the report.
- Write purpose, simple_explanation, common_warnings, what_it_measures and unclear_parts in {language}, in very simple words a school student could understand.
- "what_it_measures" is ONE short sentence saying what the test measures. Do not say whether the result is good or bad. Do not diagnose.
- NEVER guess a medicine name or a number. If something is hard to read, put it in unclear_parts instead.
- Always state the amount per dose clearly, such as "5 ml each time" or "1 tablet each time". Never use repeated-number shortcuts like "5-5" or "1-1".
- Write every sentence as a complete, grammatically correct sentence in {language}, ending with proper punctuation (use "।" in Hindi and Bengali, and "." in the other languages). Never write fragments or half sentences.
- Keep simple_explanation and common_warnings to one or two short sentences each.
- "document_kind" must be exactly one of: "prescription", "lab_report", "both", "not_medical". Use "not_medical" if the image is not a prescription or lab report.
- "photo_quality" must be exactly one of: "clear", "partly_clear", "poor". Use "clear" only if every word and number is easy to read. Use "partly_clear" if some parts are hard to read. Use "poor" if the photo is blurry, dark or cut off, so that names or numbers could be misread.
- If photo_quality is "poor", return empty medicines and lab_tests lists and explain in unclear_parts. Never guess from a blurry photo.
- Do not diagnose any disease.
- If the document has no medicines, return an empty medicines list. If it has no lab tests, return an empty lab_tests list.
"""


def analyze(image_bytes, mime_type, language):
    prompt = PROMPT.replace("{language}", language)
    last_error = None
    for model in MODELS:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                        prompt,
                    ],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = e
                print(f"[{model}] attempt {attempt + 1} failed: {e}")
                time.sleep(3 * (attempt + 1))
    raise last_error


# ---------------- Screen ----------------
st.set_page_config(page_title="MediExplain", page_icon="💊")
st.title("💊 MediExplain")

language = st.selectbox(
    "Choose your language / भाषा चुनें",
    ["English", "Hindi", "Bengali", "Kannada", "Tamil", "Telugu"],
)
T = LABELS[language]
L = LAB_LABELS[language]
S = SCHEDULE_LABELS[language]
R = REMINDER_LABELS[language]
V = TTS_LABELS[language]
P = POLISH_LABELS[language]

st.caption(T["caption"])
st.caption("🔒 " + P["privacy"])

sex = st.radio(
    L["sex_label"],
    ["female", "male"],
    format_func=lambda s: L[s],
    horizontal=True,
)

file = st.file_uploader(T["upload"], type=["png", "jpg", "jpeg"])

if file:
    st.image(fix_orientation(file.getvalue())[0], width=300)

if file and st.button(T["button"]):
    with st.spinner(T["spinner"]):
        try:
            img_bytes, img_mime = fix_orientation(file.getvalue())
            data = analyze(img_bytes, img_mime, language)
        except Exception:
            st.error(T["error"])
            st.stop()

    medicines = data.get("medicines", [])
    lab_tests = data.get("lab_tests", [])
    kind = data.get("document_kind", "")
    quality = data.get("photo_quality", "clear")
    if quality == "partly_clear" and (medicines or lab_tests):
        st.warning("⚠️ " + P["partly"])

    if medicines:
        st.subheader("💊 " + T["medicines"])
        for m in medicines:
            with st.expander(f"{m['name']} - {m['dose']}", expanded=True):
                timing = T.get(m["timing"], m["timing"])
                times = T["times"].format(n=m["times_per_day"])
                days = T["days"].format(n=m["duration_days"])
                st.write(f"**{T['take']}:** {times}, {timing}, {days}")
                st.write(f"**{T['purpose']}:** {m['purpose']}")
                st.write(m["simple_explanation"])
                st.warning(m["common_warnings"])
        for m in medicines:
            try:
                if int(m.get("times_per_day", 0)) > 4:
                    st.warning("⚠️ " + P["many_doses"].format(name=m["name"]))
            except (TypeError, ValueError):
                pass
        st.info("👶 " + KEEP_AWAY[language])
        st.subheader("🔊 " + V["title"])
        try:
            audio = speak(build_spoken_text(medicines, T, language), LANG_CODES[language])
            components.html(player_html(audio, V["speed"]), height=110)
        except Exception:
            st.caption(V["error"])
        rows = build_schedule(medicines)
        if rows:
            st.subheader("🗓️ " + S["title"])
            table = [
                {
                    S["time"]: to_12h(r["time"]),
                    S["medicine"]: f"{r['name']} {r['dose']}",
                    S["how"]: T.get(r["timing"], r["timing"]),
                }
                for r in rows
            ]
            st.table(table)
            st.caption(S["note"])
            st.download_button(
                label="📅 " + R["download"],
                data=make_ics(medicines),
                file_name="medicine_reminders.ics",
                mime="text/calendar",
                on_click="ignore",
            )
            st.caption(R["help"])

    if lab_tests:
        st.subheader("🧪 " + L["lab_title"])
        normal_count = 0
        abnormal_count = 0
        for t in lab_tests:
            try:
                value = float(t["value"])
            except (KeyError, TypeError, ValueError):
                continue
            # The AI only reads the numbers. OUR rules decide the status.
            r = check_value(t.get("test_key", "other"), value, sex)
            title = f"{t.get('test_name', '')}: {t['value']} {t.get('unit', '')}"

            if r["status"] == "normal":
                normal_count += 1
                st.success(f"✅ {title} - {L['normal']}")
            elif r["status"] == "low":
                abnormal_count += 1
                st.warning(f"🔻 {title} - {L['low']}")
            elif r["status"] == "high":
                abnormal_count += 1
                st.warning(f"🔺 {title} - {L['high']}")
            else:
                st.info(f"ℹ️ {title} - {L['unknown']}")

            if r["status"] == "unknown":
                st.caption(L["not_in_table"])
            else:
                st.caption(f"{L['normal_range']}: {r['range_text']}")
            if t.get("report_range"):
                st.caption(f"{L['report_range']}: {t['report_range']}")
                rs = report_status(value, t["report_range"])
                if rs and r["status"] in ("low", "normal", "high") and rs != r["status"]:
                    st.caption("⚠️ " + P["range_diff"])
            if t.get("what_it_measures"):
                st.write(t["what_it_measures"])

        st.markdown(
            "**" + L["summary"].format(normal=normal_count, abnormal=abnormal_count) + "**"
        )
        if abnormal_count > 0:
            st.write(L["see_doctor"])

    if not medicines and not lab_tests:
        st.info(T["none"])
        if kind == "not_medical":
            st.info(P["not_medical"])
        else:
            st.info(P["retake"])

    unclear = data.get("unclear_parts", [])
    if unclear and kind != "not_medical":
        st.info("⚠️ " + T["unclear"] + " " + ", ".join(unclear))

    st.error(T["disclaimer"])