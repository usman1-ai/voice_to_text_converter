let mediaRecorder;
let audioChunks = [];
const recordBtn = document.getElementById('recordBtn');
const stopBtn = document.getElementById('stopBtn');
const status = document.getElementById('status');
const transcriptBox = document.getElementById('transcript');
const engineSelect = document.getElementById('engine');
const durationInput = document.getElementById('duration');

async function startRecording() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];
    mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
    mediaRecorder.onstop = onStop;
    mediaRecorder.start();
    status.innerText = 'Recording...';
    recordBtn.disabled = true; stopBtn.disabled = false;

    // Auto-stop after selected duration
    const dur = Math.max(1, parseInt(durationInput.value || '5')) * 1000;
    setTimeout(() => {
      if (mediaRecorder && mediaRecorder.state === 'recording') mediaRecorder.stop();
    }, dur);
  } catch (err) {
    console.error(err);
    status.innerText = 'Microphone access denied or error';
  }
}

async function onStop() {
  status.innerText = 'Uploading and transcribing...';
  const blob = new Blob(audioChunks, { type: 'audio/wav' });
  const fd = new FormData();
  fd.append('audio_data', blob, 'recording.wav');
  fd.append('engine', engineSelect.value);

  try {
    const resp = await fetch('/upload', { method: 'POST', body: fd });
    const data = await resp.json();
    if (data.text) {
      transcriptBox.value = data.text;
      status.innerText = 'Done — transcribed';
    } else if (data.error) {
      status.innerText = 'Error: ' + data.error;
    } else {
      status.innerText = 'Unexpected response';
    }
    addFileToList(data.audio, data.text);
  } catch (err) {
    console.error(err);
    status.innerText = 'Upload or server error';
  } finally {
    recordBtn.disabled = false; stopBtn.disabled = true;
  }
}

function addFileToList(filename, text) {
  const filesList = document.getElementById('files');
  if (!filename) return;
  const li = document.createElement('li');
  const audioLink = document.createElement('a');
  audioLink.href = '/downloads/audio/' + filename;
  audioLink.innerText = filename;
  audioLink.target = '_blank';
  li.appendChild(audioLink);
  const small = document.createElement('div');
  small.style.color = '#444';
  small.style.fontSize = '13px';
  small.innerText = text ? text.slice(0, 140) + (text.length>140? '...' : '') : '';
  li.appendChild(small);
  filesList.prepend(li);
}

recordBtn.onclick = startRecording;
stopBtn.onclick = () => mediaRecorder && mediaRecorder.state === 'recording' && mediaRecorder.stop();
