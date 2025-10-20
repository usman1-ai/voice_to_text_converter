# Voice-to-Text Flask Web App — Prototype

## Setup (basic)
1. Python 3.8+ installed
2. Create and activate virtualenv (recommended):
   python -m venv venv
   source venv/bin/activate   # Linux / macOS
   venv\\Scripts\\activate    # Windows
3. Install requirements:
   pip install -r requirements.txt
   # If using whisper (optional):
   pip install -U openai-whisper torch

4. Run the app:
   python app.py

5. Open browser: http://127.0.0.1:5000/

## Notes
- Whisper is optional and runs server-side — install torch & whisper for it to work.
- The page records from your browser (microphone permission required).
- Files saved in /audio_files and /output.
