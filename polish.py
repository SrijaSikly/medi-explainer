# Small helpers: straighten photos, compare lab ranges, and extra screen text.

import io
import re
from PIL import Image, ImageOps


def fix_orientation(image_bytes, max_side=1600):
    """Rotates sideways phone photos upright and shrinks very large ones."""
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageOps.exif_transpose(img)
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue(), "image/jpeg"


def parse_range(text):
    """Reads '12.0 - 15.0', 'below 200', 'up to 4.5' or 'above 40' into (low, high)."""
    if not text:
        return None
    t = str(text).lower()
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]
    if len(nums) >= 2:
        return (min(nums[:2]), max(nums[:2]))
    if len(nums) == 1:
        if any(w in t for w in ("below", "<", "up to", "upto", "less", "under")):
            return (None, nums[0])
        if any(w in t for w in (">", "above", "more", "over")):
            return (nums[0], None)
    return None


def report_status(value, report_range_text):
    """Status according to the range printed on the report. None if unsure."""
    rng = parse_range(report_range_text)
    if rng is None:
        return None
    low, high = rng
    # If the units look different (e.g. lakh vs full number), do not compare.
    if high is not None and value > high * 20:
        return None
    if low is not None and low > 0 and value < low / 20:
        return None
    if low is not None and value < low:
        return "low"
    if high is not None and value > high:
        return "high"
    return "normal"


POLISH_LABELS = {
    "English": {
        "retake": "Please take a clearer, upright photo in good light and try again.",
        "not_medical": "This doesn't look like a prescription or a lab report.",
        "range_diff": "Your lab's printed range is a little different from ours. Please follow the range printed on your report and ask your doctor.",
        "many_doses": "{name} is written more than 4 times a day. The timetable shows only 4 doses. Please follow your doctor's exact instructions.",
        "privacy": "Your photo is used only to read it and is not saved by this app. This demo uses a free Google AI service, so please upload only sample documents, not real patient records.",
    },
    "Hindi": {
        "retake": "कृपया अच्छी रोशनी में सीधी और साफ़ फ़ोटो लेकर दोबारा कोशिश करें।",
        "not_medical": "यह प्रिस्क्रिप्शन या लैब रिपोर्ट जैसा नहीं लग रहा।",
        "range_diff": "आपकी लैब में छपी सीमा हमारी सीमा से थोड़ी अलग है। कृपया अपनी रिपोर्ट में छपी सीमा देखें और डॉक्टर से पूछें।",
        "many_doses": "{name} दिन में 4 बार से ज़्यादा लिखी गई है। समय-सारिणी में सिर्फ़ 4 खुराकें दिखती हैं। कृपया डॉक्टर के बताए अनुसार ही लें।",
        "privacy": "आपकी फ़ोटो सिर्फ़ पढ़ने के लिए इस्तेमाल होती है और यह ऐप उसे सेव नहीं करता। यह डेमो Google की मुफ़्त AI सेवा इस्तेमाल करता है, इसलिए कृपया केवल नमूना दस्तावेज़ अपलोड करें, असली मरीज़ों के रिकॉर्ड नहीं।",
    },
    "Bengali": {
        "retake": "অনুগ্রহ করে ভালো আলোয় সোজা ও স্পষ্ট ছবি তুলে আবার চেষ্টা করুন।",
        "not_medical": "এটি প্রেসক্রিপশন বা ল্যাব রিপোর্টের মতো মনে হচ্ছে না।",
        "range_diff": "আপনার ল্যাবে ছাপা সীমা আমাদের সীমা থেকে একটু আলাদা। অনুগ্রহ করে রিপোর্টে ছাপা সীমা দেখুন এবং ডাক্তারকে জিজ্ঞাসা করুন।",
        "many_doses": "{name} দিনে ৪ বারের বেশি লেখা আছে। সময়সূচিতে শুধু ৪টি ডোজ দেখানো হয়েছে। অনুগ্রহ করে ডাক্তারের নির্দেশ অনুযায়ী খান।",
        "privacy": "আপনার ছবি শুধু পড়ার জন্য ব্যবহার হয় এবং এই অ্যাপ সেটি সংরক্ষণ করে না। এই ডেমো Google-এর বিনামূল্যের AI পরিষেবা ব্যবহার করে, তাই অনুগ্রহ করে শুধু নমুনা নথি আপলোড করুন, আসল রোগীর রেকর্ড নয়।",
    },
    "Kannada": {
        "retake": "ದಯವಿಟ್ಟು ಒಳ್ಳೆಯ ಬೆಳಕಿನಲ್ಲಿ ನೇರವಾದ, ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ತೆಗೆದು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
        "not_medical": "ಇದು ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್ ಅಥವಾ ಲ್ಯಾಬ್ ವರದಿಯಂತೆ ಕಾಣುತ್ತಿಲ್ಲ.",
        "range_diff": "ನಿಮ್ಮ ಲ್ಯಾಬ್‌ನಲ್ಲಿ ಮುದ್ರಿತ ಮಿತಿ ನಮ್ಮ ಮಿತಿಗಿಂತ ಸ್ವಲ್ಪ ಭಿನ್ನವಾಗಿದೆ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ವರದಿಯಲ್ಲಿರುವ ಮಿತಿಯನ್ನು ನೋಡಿ ಮತ್ತು ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
        "many_doses": "{name} ದಿನಕ್ಕೆ 4 ಬಾರಿಗಿಂತ ಹೆಚ್ಚು ಬರೆಯಲಾಗಿದೆ. ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ಕೇವಲ 4 ಡೋಸ್‌ಗಳನ್ನು ತೋರಿಸಲಾಗಿದೆ. ದಯವಿಟ್ಟು ವೈದ್ಯರ ನಿರ್ದೇಶನದಂತೆ ತೆಗೆದುಕೊಳ್ಳಿ.",
        "privacy": "ನಿಮ್ಮ ಫೋಟೋವನ್ನು ಓದಲು ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ ಮತ್ತು ಈ ಆ್ಯಪ್ ಅದನ್ನು ಉಳಿಸುವುದಿಲ್ಲ. ಈ ಡೆಮೊ Google ನ ಉಚಿತ AI ಸೇವೆ ಬಳಸುತ್ತದೆ, ಆದ್ದರಿಂದ ದಯವಿಟ್ಟು ಮಾದರಿ ದಾಖಲೆಗಳನ್ನು ಮಾತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ, ನಿಜವಾದ ರೋಗಿಗಳ ದಾಖಲೆಗಳನ್ನಲ್ಲ.",
    },
    "Tamil": {
        "retake": "நல்ல வெளிச்சத்தில் நேராகவும் தெளிவாகவும் புகைப்படம் எடுத்து மீண்டும் முயற்சிக்கவும்.",
        "not_medical": "இது மருந்துச் சீட்டு அல்லது ஆய்வக அறிக்கை போலத் தெரியவில்லை.",
        "range_diff": "உங்கள் ஆய்வகத்தில் அச்சிடப்பட்ட வரம்பு எங்கள் வரம்பிலிருந்து சற்று வேறுபடுகிறது. உங்கள் அறிக்கையில் உள்ள வரம்பைப் பார்த்து மருத்துவரிடம் கேளுங்கள்.",
        "many_doses": "{name} ஒரு நாளைக்கு 4 முறைக்கு மேல் எழுதப்பட்டுள்ளது. அட்டவணையில் 4 டோஸ்கள் மட்டுமே காட்டப்படுகின்றன. மருத்துவரின் அறிவுரைப்படி எடுத்துக்கொள்ளுங்கள்.",
        "privacy": "உங்கள் புகைப்படம் படிப்பதற்கு மட்டுமே பயன்படுத்தப்படுகிறது, இந்த ஆப் அதைச் சேமிக்காது. இந்த டெமோ Google-இன் இலவச AI சேவையைப் பயன்படுத்துகிறது, எனவே மாதிரி ஆவணங்களை மட்டும் பதிவேற்றவும், உண்மையான நோயாளி பதிவுகளை அல்ல.",
    },
    "Telugu": {
        "retake": "దయచేసి మంచి వెలుతురులో నేరుగా, స్పష్టంగా ఫోటో తీసి మళ్లీ ప్రయత్నించండి.",
        "not_medical": "ఇది ప్రిస్క్రిప్షన్ లేదా ల్యాబ్ రిపోర్ట్‌లా కనిపించడం లేదు.",
        "range_diff": "మీ ల్యాబ్‌లో ముద్రించిన పరిధి మా పరిధికి కొంచెం భిన్నంగా ఉంది. దయచేసి మీ రిపోర్ట్‌లోని పరిధిని చూసి డాక్టర్‌ను అడగండి.",
        "many_doses": "{name} రోజుకు 4 సార్లకంటే ఎక్కువ రాసి ఉంది. షెడ్యూల్‌లో 4 డోస్‌లు మాత్రమే చూపిస్తున్నాం. దయచేసి డాక్టర్ సూచనల ప్రకారం వేసుకోండి.",
        "privacy": "మీ ఫోటో చదవడానికి మాత్రమే ఉపయోగిస్తాం, ఈ యాప్ దాన్ని సేవ్ చేయదు. ఈ డెమో Google ఉచిత AI సేవను ఉపయోగిస్తుంది, కాబట్టి దయచేసి నమూనా పత్రాలను మాత్రమే అప్‌లోడ్ చేయండి, నిజమైన రోగుల రికార్డులను కాదు.",
    },
}
PARTLY = {
    "English": "The photo was not fully clear. Please double-check every name and number with your pharmacist or doctor.",
    "Hindi": "फ़ोटो पूरी तरह साफ़ नहीं थी। कृपया हर नाम और संख्या अपने फ़ार्मासिस्ट या डॉक्टर से दोबारा जाँच लें।",
    "Bengali": "ছবিটি পুরোপুরি স্পষ্ট ছিল না। অনুগ্রহ করে প্রতিটি নাম ও সংখ্যা আপনার ফার্মাসিস্ট বা ডাক্তারের কাছ থেকে আবার যাচাই করে নিন।",
    "Kannada": "ಫೋಟೋ ಸಂಪೂರ್ಣ ಸ್ಪಷ್ಟವಾಗಿರಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಪ್ರತಿ ಹೆಸರು ಮತ್ತು ಸಂಖ್ಯೆಯನ್ನು ನಿಮ್ಮ ಔಷಧಿ ಅಂಗಡಿಯವರು ಅಥವಾ ವೈದ್ಯರ ಬಳಿ ಮತ್ತೊಮ್ಮೆ ಪರಿಶೀಲಿಸಿ.",
    "Tamil": "புகைப்படம் முழுமையாகத் தெளிவாக இல்லை. ஒவ்வொரு பெயரையும் எண்ணையும் உங்கள் மருந்தாளர் அல்லது மருத்துவரிடம் மீண்டும் சரிபார்த்துக்கொள்ளுங்கள்.",
    "Telugu": "ఫోటో పూర్తిగా స్పష్టంగా లేదు. దయచేసి ప్రతి పేరు, సంఖ్యను మీ ఫార్మసిస్ట్ లేదా డాక్టర్‌తో మళ్లీ సరిచూసుకోండి.",
}
for _lang, _text in PARTLY.items():
    POLISH_LABELS[_lang]["partly"] = _text