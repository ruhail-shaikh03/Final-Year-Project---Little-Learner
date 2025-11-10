from pydub import AudioSegment

def crop_audio(input_path, output_path, start_time, end_time):
    """
    Crops an audio file from start_time to end_time.

    Args:
        input_path (str): Path to the input audio file.
        output_path (str): Path to save the cropped audio file.
        start_time (float): Start time in seconds.
        end_time (float): End time in seconds.
    """
    try:
        # Load the audio file
        audio = AudioSegment.from_file(input_path)
        
        # Convert start and end times to milliseconds
        start_ms = start_time * 1000
        end_ms = end_time * 1000
        
        # Crop the audio
        cropped_audio = audio[start_ms:end_ms]
        
        # Export the cropped audio to the output path
        cropped_audio.export(output_path, format="wav")
        print(f"Cropped audio saved to {output_path}")
        
    except Exception as e:
        print(f"Error: {e}")

# Example Usage
if __name__ == "__main__":
    input_file = r"D:\GitHub\FYP\FYP24-Little-Learner\Noise_Removed_Dataset\20\13_NR.wav"  # Replace with your file
    output_file = r"D:\GitHub\FYP\FYP24-Little-Learner\Noise_Removed_Dataset\20\13_NR.wav"  # Desired output path
    start = 0.2 # Start time in seconds
    end = 1.5  # End time in seconds

    crop_audio(input_file, output_file, start, end)
