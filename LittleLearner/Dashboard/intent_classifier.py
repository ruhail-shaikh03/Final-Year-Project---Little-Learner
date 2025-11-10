import nltk
from nltk.corpus import cmudict
from rapidfuzz import process, fuzz
import numpy as np # linear algebra
import pandas as pd # data processing, CSV file I/O (e.g. pd.read_csv)



# Load CMU Pronouncing Dictionary
nltk.download('cmudict')
pron_dict = cmudict.dict()

# Define class words (the valid categories)
class_words = ["one","two","three","four","five","six","seven","eight","nine","ten",
               "eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen",
               "eighteen","nineteen","twenty","lion","elephant","deer","bird","cat",
               "cow","dog","goat","horse","owl","zebra"]

# Precompute phonemes for class words
class_phonemes = {word: " ".join(pron_dict.get(word.lower(), [["N/A"]])[0]) for word in class_words}

# Reverse dictionary: phoneme as key, word as value
phoneme_to_class_word = {v: k for k, v in class_phonemes.items()}

def get_phonemes(word):
    """Convert a word into its phoneme representation."""
    phonemes = pron_dict.get(word.lower(), [["N/A"]])
    return " ".join(phonemes[0]) if phonemes != [["N/A"]] else None

def map_to_closest_class(transcribed_word):
    """Map transcribed word strictly to the closest valid class word."""
    if transcribed_word in class_words:
        return transcribed_word  # Direct match, return as is
    
    transcribed_phoneme = get_phonemes(transcribed_word)
    
    if transcribed_phoneme and transcribed_phoneme in phoneme_to_class_word:
        return phoneme_to_class_word[transcribed_phoneme]  # Exact phoneme match

    # If no direct phoneme match, find closest class word using phoneme-based similarity
    match = process.extractOne(transcribed_phoneme, class_phonemes, scorer=fuzz.ratio) if transcribed_phoneme else None
    
    if match:
        return phoneme_to_class_word.get(match[0], transcribed_word)
    
    # Fallback: If phonemes not found, use direct fuzzy match on class words
    best_match = process.extractOne(transcribed_word, class_words, scorer=fuzz.ratio)
    
    return best_match[0] if best_match else transcribed_word

def get_match(sentence):
    words = sentence.split(" ")
    matched_words = [map_to_closest_class(word) for word in words]
    return " ".join(matched_words)
