import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory
from groq import Groq

load_dotenv()
app = Flask(__name__)
client = Groq(api_key=os.environ["GROQ_API_KEY"])

HALLUCINATIONS = {"thank you.", "thanks for watching!", "thank you", "you", "bye.", "."}
ALLOWED_MODELS = {"whisper-large-v3-turbo", "whisper-large-v3"}

@app.route("/")
def index():
    return send_from_directory("templates", "index.html")

@app.route("/transcribe", methods=["POST"])
def transcribe():
    f = request.files.get("audio")
    if not f:
        return jsonify(error="no audio"), 400
    data = f.read()
    if len(data) < 1000:
        return jsonify(text="")

    model = request.form.get("model", "whisper-large-v3-turbo")
    if model not in ALLOWED_MODELS:
        model = "whisper-large-v3-turbo"
    prompt = request.form.get("prompt", "").strip()[-220:]   # previous words = context

    try:
        kwargs = dict(
            file=(f.filename or "chunk.wav", data),
            model=model,
            language="en",
            temperature=0,
            response_format="text",
        )
        if prompt:
            kwargs["prompt"] = prompt
        text = client.audio.transcriptions.create(**kwargs).strip()

        low = text.lower()
        if low in HALLUCINATIONS or (prompt and len(low) > 3 and low in prompt.lower()):
            text = ""   # silence hallucination, or Whisper just echoed the context
        print(f"[ok] {model} {len(data)//1024} KB -> {text!r}")
        return jsonify(text=text)
    except Exception as e:
        msg = str(e)
        print("[error]", msg)
        code = 429 if ("429" in msg or "rate" in msg.lower()) else 500
        return jsonify(error=msg), code

if __name__ == "__main__":
    app.run(debug=True, port=5000)