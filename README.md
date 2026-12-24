# 💊 MediExplain

**Understand your prescription or lab report in your own language.**

🌐 **Try it live:** https://medi-explainer.streamlit.app/

> ⚠️ **This is a demo for learning, not medical advice.** Always follow your doctor's instructions. Please upload only **sample documents**, never real patient records.

---

## What is MediExplain?

Many people get a prescription or a lab report full of short forms, medicine names and numbers that are hard to read. Often it is written in a language they do not read easily.

**MediExplain** helps. You upload a photo of the document, pick your language, and the app explains it in simple words.

## What can it do?

| Feature | What it means for you |
|---|---|
| 📷 **Reads a photo** | Upload a picture of your prescription or lab report (PNG or JPG). Sideways phone photos are straightened automatically. |
| 🌍 **6 languages** | English, Hindi, Bengali, Kannada, Tamil and Telugu. |
| 💊 **Explains each medicine** | What it is for, how to take it, how many times a day, for how many days, and whether to take it before or after food. |
| ⚠️ **Common warnings** | Shows usual warnings for each medicine and flags if a dose looks unusually high. |
| 🔊 **Listen to it** | Plays the explanation as audio, with a speed control. |
| 🗓️ **Daily timetable** | Turns "3 times a day" into clock times (for example 8:00 AM, 2:00 PM, 9:00 PM). |
| ⏰ **Calendar reminders** | Download a calendar file (.ics) with a reminder for every dose. |
| 🧪 **Lab report check** | Compares your values with usual adult ranges and marks them low, high or normal. Covers 11 common tests: hemoglobin, WBC, platelets, fasting glucose, HbA1c, total / LDL / HDL cholesterol, triglycerides, creatinine and TSH. |
| 🙋 **Honest about unclear parts** | If some words in the photo cannot be read, the app says so and suggests asking your pharmacist. |

## How to use it

1. Open the live app.
2. Choose your **language**.
3. Choose your **sex** (this is only used to pick the right lab ranges).
4. **Upload a photo** of the prescription or lab report.
5. Click **Explain it to me** and read, listen to, or save the reminders.

## How it works (in simple words)

1. Your photo is cleaned up (rotated upright, made smaller).
2. It is sent to **Google Gemini**, an AI model that reads the document and returns the details in your language.
3. The app shows the result as medicines, a timetable, audio and lab results.
4. The lab "low / high" check is done by **simple rules in our own code**, not by the AI.

If the first AI model is busy, the app automatically tries the next one.

## Built with

- [Python](https://www.python.org/)
- [Streamlit](https://streamlit.io/) for the web app
- [Google Gemini](https://ai.google.dev/) (`google-genai`) to read and explain documents
- [gTTS](https://gtts.readthedocs.io/) for audio
- [Pillow](https://python-pillow.org/) for photo handling

## Run it on your own computer

You need Python 3 and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/).

```bash
# 1. Download the project
git clone https://github.com/SrijaSikly/medi-explainer.git
cd medi-explainer

# 2. Install what it needs
pip install -r requirements.txt

# 3. Add your key in a file named .env  (never share this file)
echo "GEMINI_API_KEY=your_key_here" > .env

# 4. Start the app
streamlit run app.py
```

Then open the address shown in the terminal (usually http://localhost:8501).

## Project files

| File | What it does |
|---|---|
| `app.py` | The main app screen and the logic that ties everything together |
| `lab_rules.py` | The usual adult ranges for each lab test and the low / high check |
| `lab_labels.py` | Lab test names and messages in every language |
| `schedule.py` | Turns "times per day" into clock times |
| `reminders.py` | Builds the calendar reminder file |
| `tts.py` | Turns the explanation into audio |
| `polish.py` | Photo straightening and extra messages in every language |
| `test_rules.py` | A quick test of the lab range check |

## Privacy and safety

- Your photo is used only to read it, and **this app does not save it**.
- The demo uses a **free Google AI service**, so please use **sample documents only**.
- Lab ranges are **approximate**. Real ranges differ by lab, age and sex. Always trust the range printed on your own report.
- The AI can make mistakes. **Check the details with your doctor or pharmacist** before taking any medicine.

## Team

Built for a hackathon by:

- **Srija Sikly** ([@SrijaSikly](https://github.com/SrijaSikly))
- **Mahaswi Kuttuboyina** ([@Mahaswi09](https://github.com/Mahaswi09))

## Future ideas

- Support for more languages and more lab tests
- Handwritten prescriptions
- A simple login so reminders can be saved

---

*MediExplain is for understanding only. It is not a medical device and does not give medical advice.*
