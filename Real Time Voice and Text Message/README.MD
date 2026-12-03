# 🎙️ RealTime Voice-to-Text

Live English speech-to-text in the browser. Speak into your microphone and the text appears in real time, using an AI voice detector to find your speech and Groq's Whisper models to transcribe it.

> English to English only.

## Features

- **Live transcription**: text appears every few seconds while you are still talking, not only after you stop.
- **AI voice detection** (Silero VAD): ignores keyboard noise, fans and background sound, and still picks up quiet voices.
- **No cut-off words**: a short buffer keeps the audio from just before you start speaking.
- **Two accuracy modes**: *Fast (turbo)* or *Best accuracy (large-v3)*.
- **Context-aware**: each chunk is sent to Whisper with your last few words, so punctuation and wording stay consistent across chunks.
- **Instant draft preview** (optional): grey words appear immediately while the accurate text is being transcribed.
- **Microphone picker, sensitivity slider and live level meter** for easy tuning.
- **Automatic fallback**: if the AI detector can't load, a loudness-based detector takes over.
- **Rate-limit safe**: chunks are sent one at a time, in order, with automatic retries.

## How it works

```
Microphone
   │
   ▼
Browser (templates/index.html)
   ├─ AudioWorklet captures raw audio
   ├─ Silero VAD (AI) says "speech / not speech"
   ├─ Segmenter cuts the audio into phrases at natural pauses
   └─ Phrase → 16 kHz WAV
          │  POST /transcribe (audio + model + previous words)
          ▼
Flask server (app.py)
   └─ Groq Whisper API (language = English)
          │
          ▼
Text appears on the page
```

## Tech stack

- **Backend:** Python, Flask, [Groq API](https://console.groq.com) (Whisper)
- **Frontend:** plain HTML/CSS/JavaScript, Web Audio API (AudioWorklet)
- **Voice activity detection:** [`@ricky0123/vad-web`](https://github.com/ricky0123/vad) (Silero VAD) with `onnxruntime-web`, loaded from the jsDelivr CDN

## Project structure

```
RealTime-Voice-to-Text/
├── app.py              # Flask server + Groq transcription endpoint
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Web page: mic capture, voice detection, UI
├── .env                # Your Groq API key (NOT committed)
├── .env.example        # Template for .env
└── .gitignore
```

## Requirements

- Python 3.9 or newer
- A free [Groq API key](https://console.groq.com)
- Google Chrome or Microsoft Edge (recommended)
- An internet connection (for the Groq API and the voice-detector files)

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/RealTime-Voice-to-Text.git
   cd RealTime-Voice-to-Text
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS / Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your API key**

   Copy `.env.example` to `.env` and put your key in it:
   ```
   GROQ_API_KEY=your_key_here
   ```
   No quotes, and no spaces around `=`.

5. **Run the app**
   ```bash
   python app.py
   ```

6. **Open** <http://localhost:5000> in Chrome or Edge.

## Usage

1. Click **Start** and allow microphone access.
2. Wait for the grey status line to show `smart detector`.
3. Speak normally. Text appears every few seconds.
4. Use **Copy** to copy the text, **Clear** to reset, **Stop** to finish.

### Controls

| Control | What it does |
|---|---|
| **Microphone** | Choose which input device to use |
| **Accuracy** | *Fast (turbo)* is quicker and cheaper; *Best accuracy (large-v3)* has a lower error rate |
| **Instant draft preview** | Shows grey draft words using Chrome's built-in speech recognition (this sends audio to Google). Untick to disable |
| **Sensitivity** | Higher picks up quieter speech; lower ignores more noise |
| **Level bar** | Green bar = how sure the detector is that you are speaking; red line = the level it needs to reach |

## Configuration

### Whisper models (Accuracy dropdown)

| Model | Word error rate* | Speed on Groq* | Cost per hour of audio* |
|---|---|---|---|
| `whisper-large-v3-turbo` | ~12% | 216x real time | $0.04 |
| `whisper-large-v3` | 10.3% | 189x real time | $0.111 |

\*Groq's published figures; check [Groq's docs](https://console.groq.com/docs/speech-to-text) for current numbers.

### Phrase-cutting settings

These are in the `Segmenter` class in `templates/index.html`:

| Setting | Default | Meaning |
|---|---|---|
| `preRollMs` | 400 | Audio kept from before speech starts |
| `tailMs` | 250 | Silence kept after speech |
| `silenceMs` | 600 | Pause length that ends a phrase |
| `softMs` / `softSilenceMs` | 2500 / 250 | After this much speech, a short pause is enough to send text |
| `maxMs` | 8000 | Longest chunk held before sending |
| `minSpeechMs` | 200 | Sounds shorter than this are ignored (clicks, coughs) |

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'dotenv'` | Activate the venv, then run `pip install -r requirements.txt` |
| `KeyError: 'GROQ_API_KEY'` | Create `.env` next to `app.py` with `GROQ_API_KEY=...` |
| "Not Found" page | `index.html` must be inside the `templates` folder |
| Bar doesn't move / "No audio" message | Pick another microphone in the dropdown; check your OS microphone privacy settings |
| Red "Smart detector could not start" message | Check your internet connection; the app falls back to the basic detector |
| "Rate limit - retrying..." | Groq's free plan limits requests per minute; the app retries automatically |
| Words are missed | Move Sensitivity to the right, or switch Accuracy to *Best accuracy* |
| Noise creates text | Move Sensitivity to the left |
| Old page still showing after an edit | Hard refresh with `Ctrl + Shift + R` |

The terminal running `python app.py` prints each result as `[ok] ... -> 'text'` or `[error] ...`, which helps when debugging.

## Notes and limitations

- English only (`language="en"` is set in `app.py`).
- Needs internet: Groq API for transcription, jsDelivr CDN for the voice-detector files.
- Microphone access in browsers works on `localhost` or HTTPS only.
- Text is sent after natural pauses (or every few seconds during long speech), so it appears in phrases rather than word by word. The optional grey preview fills that gap.
- Groq's free tier has request and audio-time limits.

## Security

- Never commit your `.env` file or API key. Make sure `.gitignore` contains:
  ```
  .env
  venv/
  livevenv/
  __pycache__/
  ```
- If a key is ever exposed, delete it in the Groq console and create a new one.

## Ideas for future improvements

- Save transcripts to a file (TXT / SRT)
- Remember the selected settings between visits
- Support for uploaded voice messages (audio files)
- Deploy behind HTTPS so it works on other devices

## License

Add a license of your choice (for example MIT) before publishing.

## Acknowledgements

- [Groq](https://groq.com) for fast Whisper inference
- [OpenAI Whisper](https://github.com/openai/whisper)
- [ricky0123/vad](https://github.com/ricky0123/vad) (Silero VAD for the browser)