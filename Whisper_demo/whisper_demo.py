
from transformers import WhisperProcessor, WhisperForConditionalGeneration
import torch
import pyaudio
import wave
import numpy as np
import os
import pandas as pd
import torchaudio
from speechbrain.inference.separation import SepformerSeparation as separator
from silero_vad import VADIterator
import collections
from gtts import gTTS
from pydub import AudioSegment
import gc

# ✅ Optimized Number Mappings (Avoids Re-declaring Dictionaries Each Iteration)
number_words = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20
}
number_to_words = {
    0: "zero", 1: "one", 2: "two", 3: "three", 4: "four",
    5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
    10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen",
    14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen",
    18: "eighteen", 19: "nineteen", 20: "twenty"
}

# ✅ Constants for Audio
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000  # Silero Requires 16kHz
CHUNK_SIZE = 512
RECORD_SECONDS = 2
PREV_AUDIO_SECONDS = 0.7
PREV_AUDIO_CHUNKS = int((RATE * PREV_AUDIO_SECONDS) / CHUNK_SIZE)

# ✅ Keep PyAudio Open for Performance
audio_interface = pyaudio.PyAudio()


def speak_text(text, lang='en'):
    """ Convert text to speech and play it """
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save("output.mp3")
    os.system("mpg123 output.mp3")


def record_audio(filename, vad_model):
    """ Records audio using Silero VAD for dynamic start/stop. """
    stream = audio_interface.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK_SIZE)
    frames = []
    prev_audio = collections.deque(maxlen=PREV_AUDIO_CHUNKS)
    recording = False
    vad_iterator = VADIterator(vad_model)  # ✅ Reinitialize for each cycle

    try:
        while True:
            audio_chunk = stream.read(CHUNK_SIZE, exception_on_overflow=False)
            audio_np = np.frombuffer(audio_chunk, dtype=np.int16).astype(np.float32) / 32768.0
            speech_detected = vad_iterator(audio_np, RATE)

            if not recording:
                prev_audio.append(audio_chunk)

            if speech_detected and not recording:
                print("Speech detected. Recording for 3 seconds...")
                recording = True
                frames.extend(prev_audio)
                prev_audio.clear()

                # ✅ Faster Chunk Collection
                for _ in range(int((RATE * RECORD_SECONDS) / CHUNK_SIZE)):
                    frames.append(stream.read(CHUNK_SIZE, exception_on_overflow=False))

                break  # Stop Recording

    except KeyboardInterrupt:
        print("Stopped listening.")

    # ✅ Stream remains open for better performance
    stream.stop_stream()
    stream.close()

    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(audio_interface.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))


def load_wav(filename):
    """ Loads and normalizes WAV files efficiently. """
    audio = AudioSegment.from_wav(filename)
    audio = audio.set_frame_rate(16000).set_channels(1)
    waveform = np.array(audio.get_array_of_samples(), dtype=np.float32) / np.iinfo(audio.array_type).max
    return waveform


def convert_words_to_numbers(transcription):
    """ Converts number words to numeric values. """
    return " ".join(str(number_words.get(word, word)) for word in transcription.lower().split())


def main():
    """ Main Execution Flow """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # ✅ Preload Models Once to Avoid Redundant Loading in Each Loop
    processor = WhisperProcessor.from_pretrained("Fine_Tuning/whisper-small-custom/Models/whisper/processor")
    model = WhisperForConditionalGeneration.from_pretrained("Fine_Tuning/whisper-small-custom/Models/whisper/model").to(device)  # ✅ Load on GPU

    NR_model = separator.from_hparams(
        source="speechbrain/sepformer-wham16k-enhancement",
        savedir="Fine_Tuning/whisper-small-custom/Models/NR/pretrained_models/sepformer-wham16k-enhancement",
        run_opts={"device": device}
    )

    vad_model, utils = torch.hub.load("snakers4/silero-vad", "silero_vad", force_reload=True)
    (get_speech_timestamps, _, read_audio, VADIterator, _) = utils

    # ✅ Load Quiz Data Once
    df = pd.read_excel("Quizzes/quizzes.xlsx")

    speak_text("I will ask a question and then you need to answer.")

    for i in range(7):  # ✅ Looping Over 7 Questions
        question, answer = df.loc[i, "Quiz Question"], str(df.loc[i, "Answer"])
        print(f"Question: {question}\nAnswer: {answer}")

        speak_text(question)
        record_audio("test.wav", vad_model)  

        audio_data = load_wav("test.wav")

        # ✅ Perform Noise Reduction Directly
        est_sources = NR_model.separate_file(path="test.wav")
        torchaudio.save("test.wav", est_sources[:, :, 0].detach().cpu(), 16000)

        # ✅ Move Audio Data to GPU Before Processing
        input_features = processor(audio_data, return_tensors="pt", sampling_rate=16000).input_features.to(device)

        # ✅ Generate Predictions Efficiently
        predicted_ids = model.generate(input_features)
        transcription = processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
        print("Transcription:", transcription)

        # ✅ Convert Words to Numbers
        numeric_transcription = convert_words_to_numbers(transcription)

        if numeric_transcription == answer:
            speak_text("Woohoo Correct Answer")
        else:
            speak_text(f"Incorrect Answer. You said {numeric_transcription}. Correct answer was {answer}")

        torch.cuda.empty_cache()
        gc.collect()


if __name__ == "__main__":
    main()
