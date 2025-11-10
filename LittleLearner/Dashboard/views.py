from django.shortcuts import render, redirect
from Authentication.models import Parent, Child
import Dashboard.models as Dashmodels
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import torch
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from .forms import ChildForm
import os
from django.conf import settings
from pydub import AudioSegment
import numpy as np
import wave
import random
import time
from django.views.decorators.csrf import csrf_exempt
import json
from Dashboard.intent_classifier import get_match
from silero_vad import VADIterator
import pyaudio
import collections

# Load the model and processor once at the start
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
processor = WhisperProcessor.from_pretrained("/home/farhan/Documents/venv/FYP24-Little-Learner/Fine_Tuning/whisper-small-custom/Models/whisper/processor")
model = WhisperForConditionalGeneration.from_pretrained("/home/farhan/Documents/venv/FYP24-Little-Learner/Fine_Tuning/whisper-small-custom/Models/whisper/model")
print("Model loaded")
model.to(device)

FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000  # Silero Requires 16kHz
CHUNK_SIZE = 512
RECORD_SECONDS = 2
PREV_AUDIO_SECONDS = 0.7
PREV_AUDIO_CHUNKS = int((RATE * PREV_AUDIO_SECONDS) / CHUNK_SIZE)

# ✅ Keep PyAudio Open for Performance
audio_interface = pyaudio.PyAudio()

VAD_MODEL, utils = torch.hub.load("snakers4/silero-vad", "silero_vad", force_reload=True)
(get_speech_timestamps, _, read_audio, VADIterator, _) = utils


@csrf_exempt
def record_audio_endpoint(request):
    """ Django API for recording audio using Silero VAD. """
    if request.method == "POST":
        print("test1")
        filename = "recorded_audio.wav"
        response=record_audio(filename, VAD_MODEL)
        print("test4")
        return response

    return JsonResponse({"error": "Invalid request"}, status=400)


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
    return recognize_number()

def get_questions(request, child_id, level):
    if 'user_id' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    # Fetch questions based on the selected level
    questions = list(Dashmodels.Questions.objects.filter(level=level).values('id', 'question', 'answer'))

    if not questions:
        return JsonResponse({'error': 'No questions found'}, status=404)

    # Shuffle and select 10 questions
    selected_questions = random.sample(questions, min(10, len(questions)))

    return JsonResponse({'questions': selected_questions})

@csrf_exempt
def submit_test(request, child_id, level):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print(data)
            correct_answers = data.get('correct_answers', 0)

            # Create a new test record
            test = Dashmodels.Test.objects.create(child_id=child_id, level=level, score=correct_answers)

            # Link questions to the test
            for question_id in data.get('question_ids', []):
                question = Dashmodels.Questions.objects.get(id=question_id)
                Dashmodels.TestQuestion.objects.create(test=test, question=question)

            return JsonResponse({'message': 'Test results saved', 'score': correct_answers})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request'}, status=400)

def load_audio(file):
    """
    Convert uploaded audio to 16kHz mono and return a numpy array.
    """
    try:
        # Load the audio file
        audio = AudioSegment.from_file(file)

        # Convert to 16kHz mono
        audio = audio.set_frame_rate(16000).set_channels(1)

        # Get raw audio samples
        waveform = np.array(audio.get_array_of_samples(), dtype=np.float32)

        # Normalize the samples to the range [-1, 1]
        waveform /= np.iinfo(audio.array_type).max

        print("Audio Loaded")
        return waveform
    except Exception as e:
        print(f"Error loading audio: {e}")
        raise
def Settings(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    # Fetch test data for the child
    beginner_tests = Dashmodels.Test.objects.filter(child=child, level=1).order_by('id')
    intermediate_tests = Dashmodels.Test.objects.filter(child=child, level=2).order_by('id')
    expert_tests = Dashmodels.Test.objects.filter(child=child, level=3).order_by('id')
    tests = Dashmodels.Test.objects.filter(child=child).order_by('id')

    # Prepare data for graphs
    beginner_scores = {
        'labels': [f"Test {test.id}" for test in beginner_tests],
        'scores': [test.score for test in beginner_tests],
    }
    intermediate_scores = {
        'labels': [f"Test {test.id}" for test in intermediate_tests],
        'scores': [test.score for test in intermediate_tests],
    }
    expert_scores = {
        'labels': [f"Test {test.id}" for test in expert_tests],
        'scores': [test.score for test in expert_tests],
    }
    if request.method == 'POST':
        form = ChildForm(request.POST, instance=child)
        if form.is_valid():
            form.save()
            return redirect('Settings',child_id)  # Redirect to the profile page after saving
    else:
        form = ChildForm(instance=child)
    context = {
        'parent': parent,
        'child': child,
        'form': form,
        'beginner_scores': beginner_scores,
        'intermediate_scores': intermediate_scores,
        'expert_scores': expert_scores,
        'tests': tests,
    }
    return render(request, 'Child/Settings.html', context)
@csrf_exempt
def recognize_number():
    try:
        # upload_dir = os.path.join(settings.MEDIA_ROOT, 'audio_uploads')

        # Create the directory if it doesn't exist
        # if not os.path.exists(upload_dir):
        #     os.makedirs(upload_dir)
        start=time.time()
        # # Get the uploaded audio file
        # audio_file = request.FILES['audio']

        # Define the file path where the audio file will be saved
        # file_name = os.path.splitext(audio_file.name)[0] + ".wav"
        file_name="recorded_audio.wav"
        # file_path = os.path.join(upload_dir, file_name)

        # Convert the uploaded file to WAV format using pydub
        # audio = AudioSegment.from_file(audio_file)

        # audio.export(file_path, format="wav")

        # Load and preprocess audio
        # audio_file = request.FILES['audio']
        audio_data = load_audio(file_name)
        print("test3")
        # # Prepare input features
        input_features = processor(audio_data, sampling_rate=16000, return_tensors="pt").input_features
        input_features = input_features.to(device)

        # Generate predictions
        predicted_ids = model.generate(input_features)
        transcription = processor.batch_decode(predicted_ids, skip_special_tokens=True)[0]
        transcription=get_match(transcription)
        print("Transcription:", transcription)
        print("Time: ", time.time()-start)
        return JsonResponse({'predicted_number': transcription})
    except Exception as e:
        print(f"Error: {e}")
        return {'error': 'Failed to process the audio'}

def Test(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    # Check if the Questions table is empty
    if not Dashmodels.Questions.objects.exists():
        questions_data = [
            {"level": 1, "question": "1", "answer": "one"},
            {"level": 1, "question": "2", "answer": "two"},
            {"level": 1, "question": "3", "answer": "three"},
            {"level": 1, "question": "4", "answer": "four"},
            {"level": 1, "question": "5", "answer": "five"},
            {"level": 1, "question": "6", "answer": "six"},
            {"level": 1, "question": "7", "answer": "seven"},
            {"level": 1, "question": "8", "answer": "eight"},
            {"level": 1, "question": "9", "answer": "nine"},
            {"level": 1, "question": "10", "answer": "ten"},
        ]

        # Bulk create to improve performance
        Dashmodels.Questions.objects.bulk_create([
            Dashmodels.Questions(level=data["level"], question=data["question"], answer=data["answer"])
            for data in questions_data
        ])
    context = {
        'parent': parent,
        'child': child
    }
    return render(request,'Child/Test.html', context)
def Beginner(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    if not Dashmodels.Questions.objects.exists():
        questions_data = [
            {"level": 0, "question": "bird", "answer": "bird"},
            {"level": 0, "question": "cat", "answer": "cat"},
            {"level": 0, "question": "cow", "answer": "cow"},
            {"level": 0, "question": "deer", "answer": "deer"},
            {"level": 0, "question": "dog", "answer": "dog"},
            {"level": 0, "question": "elephant", "answer": "elephant"},
            {"level": 0, "question": "goat", "answer": "goat"},
            {"level": 0, "question": "horse", "answer": "horse"},
            {"level": 0, "question": "owl", "answer": "owl"},
            {"level": 0, "question": "zebra", "answer": "zebra"},
            {"level": 1, "question": "1", "answer": "one"},
            {"level": 1, "question": "2", "answer": "two"},
            {"level": 1, "question": "3", "answer": "three"},
            {"level": 1, "question": "4", "answer": "four"},
            {"level": 1, "question": "5", "answer": "five"},
            {"level": 1, "question": "6", "answer": "six"},
            {"level": 1, "question": "7", "answer": "seven"},
            {"level": 1, "question": "8", "answer": "eight"},
            {"level": 1, "question": "9", "answer": "nine"},
            {"level": 1, "question": "10", "answer": "ten"},
            {"level": 2, "question": "1", "answer": "one"},
            {"level": 2, "question": "2", "answer": "two"},
            {"level": 2, "question": "3", "answer": "three"},
            {"level": 2, "question": "4", "answer": "four"},
            {"level": 2, "question": "5", "answer": "five"},
            {"level": 2, "question": "6", "answer": "six"},
            {"level": 2, "question": "7", "answer": "seven"},
            {"level": 2, "question": "8", "answer": "eight"},
            {"level": 2, "question": "9", "answer": "nine"},
            {"level": 2, "question": "10", "answer": "ten"},
            {"level": 2, "question": "11", "answer": "eleven"},
            {"level": 2, "question": "12", "answer": "twelve"},
            {"level": 2, "question": "13", "answer": "thirteen"},
            {"level": 2, "question": "14", "answer": "fourteen"},
            {"level": 2, "question": "15", "answer": "fifteen"},
            {"level": 2, "question": "16", "answer": "sixteen"},
            {"level": 2, "question": "17", "answer": "seventeen"},
            {"level": 2, "question": "18", "answer": "eighteen"},
            {"level": 2, "question": "19", "answer": "nineteen"},
            {"level": 2, "question": "20", "answer": "twenty"}
        ]

        # Bulk create to improve performance
        Dashmodels.Questions.objects.bulk_create([
            Dashmodels.Questions(level=data["level"], question=data["question"], answer=data["answer"])
            for data in questions_data
        ])
    context = {
        'parent': parent,
        'child': child,
        'level': 1
    }
    return render(request,'Child/Beginner.html', context)

def Animal(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    if not Dashmodels.Questions.objects.exists():
        questions_data = [
            {"level": 0, "question": "bird", "answer": "bird"},
            {"level": 0, "question": "cat", "answer": "cat"},
            {"level": 0, "question": "cow", "answer": "cow"},
            {"level": 0, "question": "deer", "answer": "deer"},
            {"level": 0, "question": "dog", "answer": "dog"},
            {"level": 0, "question": "elephant", "answer": "elephant"},
            {"level": 0, "question": "goat", "answer": "goat"},
            {"level": 0, "question": "horse", "answer": "horse"},
            {"level": 0, "question": "owl", "answer": "owl"},
            {"level": 0, "question": "zebra", "answer": "zebra"},
            {"level": 1, "question": "1", "answer": "one"},
            {"level": 1, "question": "2", "answer": "two"},
            {"level": 1, "question": "3", "answer": "three"},
            {"level": 1, "question": "4", "answer": "four"},
            {"level": 1, "question": "5", "answer": "five"},
            {"level": 1, "question": "6", "answer": "six"},
            {"level": 1, "question": "7", "answer": "seven"},
            {"level": 1, "question": "8", "answer": "eight"},
            {"level": 1, "question": "9", "answer": "nine"},
            {"level": 1, "question": "10", "answer": "ten"},
            {"level": 2, "question": "1", "answer": "one"},
            {"level": 2, "question": "2", "answer": "two"},
            {"level": 2, "question": "3", "answer": "three"},
            {"level": 2, "question": "4", "answer": "four"},
            {"level": 2, "question": "5", "answer": "five"},
            {"level": 2, "question": "6", "answer": "six"},
            {"level": 2, "question": "7", "answer": "seven"},
            {"level": 2, "question": "8", "answer": "eight"},
            {"level": 2, "question": "9", "answer": "nine"},
            {"level": 2, "question": "10", "answer": "ten"},
            {"level": 2, "question": "11", "answer": "eleven"},
            {"level": 2, "question": "12", "answer": "twelve"},
            {"level": 2, "question": "13", "answer": "thirteen"},
            {"level": 2, "question": "14", "answer": "fourteen"},
            {"level": 2, "question": "15", "answer": "fifteen"},
            {"level": 2, "question": "16", "answer": "sixteen"},
            {"level": 2, "question": "17", "answer": "seventeen"},
            {"level": 2, "question": "18", "answer": "eighteen"},
            {"level": 2, "question": "19", "answer": "nineteen"},
            {"level": 2, "question": "20", "answer": "twenty"}
        ]

        # Bulk create to improve performance
        Dashmodels.Questions.objects.bulk_create([
            Dashmodels.Questions(level=data["level"], question=data["question"], answer=data["answer"])
            for data in questions_data
        ])
    context = {
        'parent': parent,
        'child': child,
        'level': 0
    }
    return render(request,'Child/Animal.html', context)


def Intermediate(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    if not Dashmodels.Questions.objects.exists():
        questions_data = [
            {"level": 0, "question": "bird", "answer": "bird"},
            {"level": 0, "question": "cat", "answer": "cat"},
            {"level": 0, "question": "cow", "answer": "cow"},
            {"level": 0, "question": "deer", "answer": "deer"},
            {"level": 0, "question": "dog", "answer": "dog"},
            {"level": 0, "question": "elephant", "answer": "elephant"},
            {"level": 0, "question": "goat", "answer": "goat"},
            {"level": 0, "question": "horse", "answer": "horse"},
            {"level": 0, "question": "owl", "answer": "owl"},
            {"level": 0, "question": "zebra", "answer": "zebra"},
            {"level": 1, "question": "1", "answer": "one"},
            {"level": 1, "question": "2", "answer": "two"},
            {"level": 1, "question": "3", "answer": "three"},
            {"level": 1, "question": "4", "answer": "four"},
            {"level": 1, "question": "5", "answer": "five"},
            {"level": 1, "question": "6", "answer": "six"},
            {"level": 1, "question": "7", "answer": "seven"},
            {"level": 1, "question": "8", "answer": "eight"},
            {"level": 1, "question": "9", "answer": "nine"},
            {"level": 1, "question": "10", "answer": "ten"},
            {"level": 2, "question": "1", "answer": "one"},
            {"level": 2, "question": "2", "answer": "two"},
            {"level": 2, "question": "3", "answer": "three"},
            {"level": 2, "question": "4", "answer": "four"},
            {"level": 2, "question": "5", "answer": "five"},
            {"level": 2, "question": "6", "answer": "six"},
            {"level": 2, "question": "7", "answer": "seven"},
            {"level": 2, "question": "8", "answer": "eight"},
            {"level": 2, "question": "9", "answer": "nine"},
            {"level": 2, "question": "10", "answer": "ten"},
            {"level": 2, "question": "11", "answer": "eleven"},
            {"level": 2, "question": "12", "answer": "twelve"},
            {"level": 2, "question": "13", "answer": "thirteen"},
            {"level": 2, "question": "14", "answer": "fourteen"},
            {"level": 2, "question": "15", "answer": "fifteen"},
            {"level": 2, "question": "16", "answer": "sixteen"},
            {"level": 2, "question": "17", "answer": "seventeen"},
            {"level": 2, "question": "18", "answer": "eighteen"},
            {"level": 2, "question": "19", "answer": "nineteen"},
            {"level": 2, "question": "20", "answer": "twenty"}
        ]

        # Bulk create to improve performance
        Dashmodels.Questions.objects.bulk_create([
            Dashmodels.Questions(level=data["level"], question=data["question"], answer=data["answer"])
            for data in questions_data
        ])
    context = {
        'parent': parent,
        'child': child,
        'level': 2
    }
    return render(request,'Child/Intermediate.html', context)

def Expert(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    # Check if there are any questions with level 3
    if not Dashmodels.Questions.objects.filter(level=3).exists():
        # Load the XLSX file (Replace 'questions.xlsx' with your actual file path)
        file_path = "Questions/quizzes.xlsx"  # Update with the correct file path
        df = pd.read_excel(file_path, header=None)  # Load without headers

        # Ensure there are at least two columns
        if df.shape[1] >= 2:
            df = df.iloc[1:]  # Skip the first row (as it contains headers)

            questions_data = [
                Dashmodels.Questions(level=3, question=row[0], answer=row[1])  # First column -> Answer, Second column -> Question
                for _, row in df.iterrows()
            ]

            # Bulk insert into the database
            Dashmodels.Questions.objects.bulk_create(questions_data)
        else:
            print("Error: The XLSX file must have at least two columns (answers, questions).")
    context = {
        'parent': parent,
        'child': child,
        'level': 3
    }
    return render(request,'Child/Expert.html', context)

def Dashboard(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    child = Child.objects.get(id=child_id)
    context = {
        'parent': parent,
        'child': child
    }
    return render(request, 'Child/Dashboard.html', context)
