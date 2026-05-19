import threading
import time
import numpy as np
import pyaudio
from tkinter import Tk, StringVar
from tkinter import ttk
from ahk import AHK

try:
    ahk = AHK()
except Exception as e:
    print(str(e) + "\nThis probably means you don't have AHK installed. Download it here: https://www.autohotkey.com")
    input("")

SAMPLE_RATE = 44100
CHUNK_SIZE = 1024

# Maps note names to the keyboard keys they trigger in Rocket League
INPUT_MAP = {
    "B5": ["w"],
    "A5": ["w", "a"],
    "F5": ["s"],
    "G5": ["w", "d"],
    "D6": ["k"],
    "D5": ["j"],
    "E5": ["l"],
}

pressed_keys = []
status_text = ""
last_note = None
listening = False
listen_thread = None
audio_stream = None
stream = None
root = None
status = None
start_button = None


def midi_to_note_name(midi_note):
    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    note_name = note_names[midi_note % 12]
    octave = midi_note // 12 - 1
    return f"{note_name}{octave}"


def estimate_note(audio_data):
    amplitude = np.max(np.abs(audio_data))
    if amplitude < 0.01:
        return None, amplitude

    stft = np.abs(np.fft.rfft(audio_data))
    max_magnitude_index = np.argmax(stft)
    frequency = max_magnitude_index * SAMPLE_RATE / len(audio_data)

    if frequency <= 0:
        return None, amplitude

    midi_note = int(69 + 12 * np.log2(frequency / 440.0))
    return midi_to_note_name(midi_note), amplitude


def translate_note(note):
    global last_note, pressed_keys

    # Release all keys when silence is detected
    if note is None:
        for key in list(pressed_keys):
            ahk.key_up(key)
            pressed_keys.remove(key)
        last_note = None
        return

    if note not in INPUT_MAP:
        last_note = note
        return

    # Release keys that are no longer needed
    new_keys = INPUT_MAP[note]
    for key in list(pressed_keys):
        if key not in new_keys:
            ahk.key_up(key)
            pressed_keys.remove(key)

    # Press new keys
    for key in new_keys:
        if key not in pressed_keys:
            ahk.key_down(key)
            pressed_keys.append(key)

    last_note = note


def listen():
    global stream, status_text
    stream = audio_stream.open(
        format=pyaudio.paFloat32, channels=1, rate=SAMPLE_RATE,
        input=True, frames_per_buffer=CHUNK_SIZE
    )
    while listening:
        audio_data = np.frombuffer(stream.read(CHUNK_SIZE), dtype=np.float32)
        note, amplitude = estimate_note(audio_data)
        translate_note(note)
        action = INPUT_MAP.get(note, "None bound") if note else "Silence"
        status_text = f"Note: {note or 'None'}\nAction: {action}"
        time.sleep(0.01)
    stream.stop_stream()
    stream.close()


def update_gui():
    while True:
        if status is not None:
            status.set(status_text)
        time.sleep(0.1)


def start_stop():
    global listening, listen_thread
    if not listening:
        listening = True
        start_button["text"] = "Stop listening"
        listen_thread = threading.Thread(target=listen, daemon=True)
        listen_thread.start()
    else:
        listening = False
        start_button["text"] = "Start listening"
        if listen_thread:
            listen_thread.join()


def quit_program():
    global listening
    listening = False
    if audio_stream:
        audio_stream.terminate()
    root.quit()


def main():
    global audio_stream, root, status, start_button

    audio_stream = pyaudio.PyAudio()
    root = Tk()
    root.title("Instrument to Rocket League")

    frm = ttk.Frame(root, padding=10)
    frm.grid()
    frm.grid_columnconfigure(0, minsize=200)

    status = StringVar()
    ttk.Label(frm, textvariable=status).grid(column=0, row=0)
    start_button = ttk.Button(frm, text="Start listening", command=start_stop)
    start_button.grid(column=1, row=2)
    ttk.Button(frm, text="Quit", command=quit_program).grid(column=1, row=3)

    gui_thread = threading.Thread(target=update_gui, daemon=True)
    gui_thread.start()

    root.mainloop()


if __name__ == '__main__':
    main()
