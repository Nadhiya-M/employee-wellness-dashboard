from flask import Flask, render_template, request
from textblob import TextBlob
from googletrans import Translator
import os

app = Flask(__name__)
translator = Translator()

# -----------------------
# Emotion Detection
# -----------------------
def detect_emotion(text):
    text = text.lower()

    if "happy" in text or "excited" in text or "joy" in text:
        return "Happy 😊"

    elif "sad" in text or "cry" in text or "depressed" in text or "lonely" in text:
        return "Sad 😢"

    elif "angry" in text or "hate" in text or "frustrated" in text:
        return "Angry 😡"

    elif ("stress" in text or 
          "stressed" in text or 
          "anxious" in text or 
          "overwhelmed" in text or
          "pressure" in text or
          "tension" in text or
          "worried" in text or
          "anxiety" in text):
        return "Anxious 😰"

    else:
        return "Neutral 😐"


# -----------------------
# Risk Detection
# -----------------------
def check_risk(text):
    risk_words = [
        "suicide",
        "kill myself",
        "die",
        "want to die",
        "end my life",
        "hopeless"
    ]

    text = text.lower()
    for word in risk_words:
        if word in text:
            return True
    return False


# -----------------------
# Response Generator
# -----------------------
def generate_response(emotion):

    if "Happy" in emotion:
        return "That's wonderful to hear! Keep spreading positivity 😊"

    elif "Sad" in emotion:
        return "I'm really sorry you're feeling sad. Remember, it's okay to take things one step at a time."

    elif "Angry" in emotion:
        return "It sounds like something upset you. Try taking deep breaths before reacting."

    elif "Anxious" in emotion:
        return "It seems you're feeling stressed or overwhelmed. Try taking a short break and breathing slowly."

    elif "Neutral" in emotion:
        return "Thank you for sharing your feelings. I'm here to listen."

    else:
        return "I'm here for you. Feel free to share more."


# -----------------------
# Route
# -----------------------
@app.route("/", methods=["GET", "POST"])
def home():

    sentiment = ""
    polarity = ""
    confidence = ""
    emotion = ""
    response_message = ""
    risk_alert = ""
    emoji = ""

    if request.method == "POST":

        user_input = request.form["text"]

        # Detect language
        detected_lang = translator.detect(user_input).lang

        # Translate to English
        translated_text = translator.translate(user_input, dest="en").text

        # Sentiment Analysis
        blob = TextBlob(translated_text)
        polarity = blob.sentiment.polarity
        confidence = round(abs(polarity), 2)

        # Improved threshold logic
        if polarity > 0.2:
            sentiment = "Positive"
            emoji = "😊"
        elif polarity < -0.2:
            sentiment = "Negative"
            emoji = "😢"
        else:
            sentiment = "Neutral"
            emoji = "😐"

        # Emotion Detection
        emotion = detect_emotion(translated_text)

        # Risk Detection
        if check_risk(translated_text):
            risk_alert = "⚠ Please seek professional help immediately."

        # Generate Response based on emotion
        response_message = generate_response(emotion)

        # Translate response back to original language
        response_message = translator.translate(response_message, dest=detected_lang).text

        # Ensure data folder exists
        os.makedirs("data", exist_ok=True)

        # Save logs
        with open("data/logs.txt", "a", encoding="utf-8") as f:
            f.write(f"{user_input} | {sentiment} | {emotion}\n")

    return render_template("index.html",
                           sentiment=sentiment,
                           polarity=polarity,
                           confidence=confidence,
                           emotion=emotion,
                           response=response_message,
                           risk_alert=risk_alert,
                           emoji=emoji)


if __name__ == "__main__":
    app.run(debug=True)
