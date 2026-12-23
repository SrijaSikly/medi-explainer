# Builds a calendar (.ics) file with a reminder for every dose.

import uuid
from datetime import datetime, timedelta, timezone
from schedule import build_schedule


def _escape(text):
    """Calendar files need these characters escaped."""
    return (str(text).replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def make_ics(medicines):
    rows = build_schedule(medicines)
    now = datetime.now()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//MediExplain//EN",
        "CALSCALE:GREGORIAN",
    ]

    for r in rows:
        hour, minute = int(r["time"][:2]), int(r["time"][3:])
        start = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if start <= now:  # that time has passed today, so start tomorrow
            start += timedelta(days=1)

        days = r["days"] if 1 <= r["days"] <= 90 else 1
        title = f"Take {r['name']} {r['dose']}".strip()

        lines += [
            "BEGIN:VEVENT",
            f"UID:{uuid.uuid4()}@mediexplain",
            f"DTSTAMP:{stamp}",
            f"DTSTART:{start.strftime('%Y%m%dT%H%M%S')}",
            "DURATION:PT15M",
            f"RRULE:FREQ=DAILY;COUNT={days}",
            f"SUMMARY:{_escape(title)}",
            "DESCRIPTION:" + _escape("Follow your doctor's instructions. Created by MediExplain."),
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            "DESCRIPTION:Medicine time",
            "TRIGGER:PT0M",
            "END:VALARM",
            "END:VEVENT",
        ]

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines).encode("utf-8")


REMINDER_LABELS = {
    "English": {
        "download": "Download calendar reminders (.ics)",
        "help": "Open the downloaded file to add reminders to your phone or computer calendar. An alarm is added at every dose time.",
    },
    "Hindi": {
        "download": "कैलेंडर रिमाइंडर डाउनलोड करें (.ics)",
        "help": "डाउनलोड की गई फ़ाइल खोलें, इससे आपके फ़ोन या कंप्यूटर के कैलेंडर में रिमाइंडर जुड़ जाएँगे। हर खुराक के समय अलार्म बजेगा।",
    },
    "Bengali": {
        "download": "ক্যালেন্ডার রিমাইন্ডার ডাউনলোড করুন (.ics)",
        "help": "ডাউনলোড করা ফাইলটি খুলুন, তাহলে আপনার ফোন বা কম্পিউটারের ক্যালেন্ডারে রিমাইন্ডার যোগ হবে। প্রতিটি ডোজের সময় অ্যালার্ম বাজবে।",
    },
    "Kannada": {
        "download": "ಕ್ಯಾಲೆಂಡರ್ ರಿಮೈಂಡರ್ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ (.ics)",
        "help": "ಡೌನ್‌ಲೋಡ್ ಆದ ಫೈಲ್ ತೆರೆಯಿರಿ, ನಿಮ್ಮ ಫೋನ್ ಅಥವಾ ಕಂಪ್ಯೂಟರ್ ಕ್ಯಾಲೆಂಡರ್‌ಗೆ ರಿಮೈಂಡರ್‌ಗಳು ಸೇರುತ್ತವೆ. ಪ್ರತಿ ಡೋಸ್ ಸಮಯದಲ್ಲಿ ಅಲಾರಾಂ ಬರುತ್ತದೆ.",
    },
    "Tamil": {
        "download": "நாட்காட்டி நினைவூட்டல்களைப் பதிவிறக்கவும் (.ics)",
        "help": "பதிவிறக்கிய கோப்பைத் திறந்தால் உங்கள் தொலைபேசி அல்லது கணினி நாட்காட்டியில் நினைவூட்டல்கள் சேரும். ஒவ்வொரு மருந்து நேரத்திலும் அலாரம் ஒலிக்கும்.",
    },
    "Telugu": {
        "download": "క్యాలెండర్ రిమైండర్లను డౌన్‌లోడ్ చేయండి (.ics)",
        "help": "డౌన్‌లోడ్ చేసిన ఫైల్‌ను తెరిస్తే మీ ఫోన్ లేదా కంప్యూటర్ క్యాలెండర్‌లో రిమైండర్లు చేరతాయి. ప్రతి డోస్ సమయంలో అలారం మోగుతుంది.",
    },
}