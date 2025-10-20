import os
from flask import Flask, render_template, request, jsonify, send_from_directory
import speech_recognition as sr
from datetime import datetime

# Optional Whisper import — only import if available
try:
    import whisper
    WHISPER_AVAILABLE = True
except Exception:
    WHISPER_AVAILABLE = False

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'audio_files')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Load whisper model lazily (if desired)
_whisper_model = None

def get_whisper_model(name='base'):
    global _whisper_model
    if not WHISPER_AVAILABLE:
        return None
    if _whisper_model is None:
        _whisper_model = whisper.load_model(name)
    return _whisper_model

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_audio():
    if 'audio_data' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    audio_file = request.files['audio_data']
    engine = request.form.get('engine', 'google')  # 'google' or 'whisper'

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"recording_{timestamp}.wav"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    audio_file.save(filepath)

    result_text = ''

    # If user requested whisper and it's available, use it
    if engine == 'whisper' and WHISPER_AVAILABLE:
        try:
            model = get_whisper_model('base')
            res = model.transcribe(filepath)
            result_text = res.get('text', '')
        except Exception as e:
            result_text = f'Whisper error: {str(e)}'
    else:
        # Fallback to Google via SpeechRecognition
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(filepath) as source:
                audio = recognizer.record(source)
                result_text = recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            result_text = 'Could not understand audio.'
        except sr.RequestError as e:
            result_text = f'Could not request results from Google Speech Recognition service; {e}'
        except Exception as e:
            result_text = f'Error processing audio: {e}'

    # Save the text
    outpath = os.path.join(OUTPUT_FOLDER, f'result_{timestamp}.txt')
    try:
        with open(outpath, 'w', encoding='utf-8') as f:
            f.write(result_text)
    except Exception:
        pass

    return jsonify({'text': result_text, 'audio': filename})

@app.route('/downloads/<path:fn>')
def download_file(fn):
    # Serve files from output or audio_files folders
    if fn.startswith('audio/'):
        return send_from_directory(UPLOAD_FOLDER, fn.replace('audio/', ''))
    if fn.startswith('output/'):
        return send_from_directory(OUTPUT_FOLDER, fn.replace('output/', ''))
    return '', 404

if __name__ == '__main__':
    app.run(debug=True)
