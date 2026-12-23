# Turns "times per day" into clock times, and holds the screen text for the timetable.

TIME_SLOTS = {
    1: ["09:00"],
    2: ["08:00", "20:00"],
    3: ["08:00", "14:00", "21:00"],
    4: ["07:00", "12:00", "17:00", "22:00"],
}


def to_12h(t):
    """'20:00' -> '8:00 PM'"""
    hour, minute = int(t[:2]), t[3:]
    suffix = "AM" if hour < 12 else "PM"
    hour = hour % 12 or 12
    return f"{hour}:{minute} {suffix}"


def build_schedule(medicines):
    """One row per dose. Python rules choose the times, not the AI."""
    rows = []
    for m in medicines:
        try:
            n = int(m.get("times_per_day", 0))
        except (TypeError, ValueError):
            continue
        if n < 1:
            continue
        n = min(n, 4)  # we only support up to 4 doses a day
        try:
            days = int(m.get("duration_days", 0))
        except (TypeError, ValueError):
            days = 0
        slots = ["22:00"] if m.get("timing") == "bedtime" else TIME_SLOTS[n]
        for slot in slots:
            rows.append({
                "time": slot,
                "name": m.get("name", ""),
                "dose": m.get("dose", ""),
                "timing": m.get("timing", "any_time"),
                "days": days,
            })
    rows.sort(key=lambda r: r["time"])
    return rows


SCHEDULE_LABELS = {
    "English": {
        "title": "Your daily timetable", "time": "Time", "medicine": "Medicine",
        "how": "How to take",
        "note": "These times are suggestions. If your doctor gave different times, follow your doctor.",
    },
    "Hindi": {
        "title": "आपकी रोज़ की समय-सारिणी", "time": "समय", "medicine": "दवा",
        "how": "कैसे लें",
        "note": "ये समय सुझाव हैं। अगर डॉक्टर ने अलग समय बताया है तो वही मानें।",
    },
    "Bengali": {
        "title": "আপনার দৈনিক সময়সূচি", "time": "সময়", "medicine": "ওষুধ",
        "how": "কীভাবে খাবেন",
        "note": "এই সময়গুলো পরামর্শ মাত্র। ডাক্তার অন্য সময় বললে সেটাই মানুন।",
    },
    "Kannada": {
        "title": "ನಿಮ್ಮ ದಿನದ ವೇಳಾಪಟ್ಟಿ", "time": "ಸಮಯ", "medicine": "ಔಷಧಿ",
        "how": "ಹೇಗೆ ತೆಗೆದುಕೊಳ್ಳಬೇಕು",
        "note": "ಈ ಸಮಯಗಳು ಸಲಹೆ ಮಾತ್ರ. ವೈದ್ಯರು ಬೇರೆ ಸಮಯ ಹೇಳಿದ್ದರೆ ಅದನ್ನೇ ಪಾಲಿಸಿ.",
    },
    "Tamil": {
        "title": "உங்கள் தினசரி அட்டவணை", "time": "நேரம்", "medicine": "மருந்து",
        "how": "எப்படி எடுத்துக்கொள்வது",
        "note": "இந்த நேரங்கள் பரிந்துரை மட்டுமே. மருத்துவர் வேறு நேரம் சொன்னால் அதைப் பின்பற்றுங்கள்.",
    },
    "Telugu": {
        "title": "మీ రోజువారీ షెడ్యూల్", "time": "సమయం", "medicine": "మందు",
        "how": "ఎలా వేసుకోవాలి",
        "note": "ఈ సమయాలు సూచనలు మాత్రమే. డాక్టర్ వేరే సమయాలు చెప్పి ఉంటే వాటినే పాటించండి.",
    },
}