from pytube import YouTube
from moviepy.editor import AudioFileClip
from .get_page_metadata import extract_video_id
import os
from google.cloud import speech, storage
import subprocess
import glob

def delete_local_files(directory):

    # Create patterns to match all .mp4 and .wav files
    mp4_pattern = os.path.join(directory, '*.mp4')
    wav_pattern = os.path.join(directory, '*.wav')

    # Use glob.glob to find all files matching the patterns
    mp4_files = glob.glob(mp4_pattern)
    wav_files = glob.glob(wav_pattern)

    # Combine the lists of files
    all_files = mp4_files + wav_files

    # Iterate over the list of files and remove each one
    for file_path in all_files:
        try:
            os.remove(file_path)
            print(f"Deleted file: {file_path}")
        except OSError as e:
            print(f"Error deleting file {file_path}: {e}")

def convert_stereo_to_mono(input_file, output_file):
    command = ['ffmpeg', '-i', input_file, '-ac', '1', output_file]
    subprocess.run(command, check=True)

def upload_blob(bucket_name, source_file_name, destination_blob_name):
    """Uploads a file to the specified bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)

    blob.upload_from_filename(source_file_name,timeout=300)

    print(f"File {source_file_name} uploaded to {destination_blob_name}.")

def download_audio(youtube_url, save_path='audios/'):
    yt = YouTube(youtube_url)
    audio_stream = yt.streams.filter(only_audio=True).first()
    audio_file = audio_stream.download(output_path=save_path)
    return audio_file  # Returns the path to the downloaded audio file

def convert_audio_to_wav(audio_file_path):
    audio_clip = AudioFileClip(audio_file_path)
    wav_path = audio_file_path.rsplit('.', 1)[0] + '.wav'  # Change file extension to .wav
    audio_clip.write_audiofile(wav_path, codec='pcm_s16le')  # codec for WAV format
    return wav_path

def delete_blob(bucket_name, blob_name):
    """Deletes a blob from the bucket."""
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    blob.delete()

    print(f"Blob {blob_name} deleted.")

def transcribe_gcs(gcs_uri,output_file_path):
    client = speech.SpeechClient()

    audio = speech.RecognitionAudio(uri=gcs_uri)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        language_code="en-US")

    operation = client.long_running_recognize(config=config, audio=audio)

    print("Waiting for operation to complete...")
    response = operation.result(timeout=900)  # Adjust timeout as needed

    with open(output_file_path, 'w') as file:
        for result in response.results:
            transcript = result.alternatives[0].transcript
            file.write(transcript + "\n")

def transcribe_youtube_review(url, path='audios/'):
    audio_file = download_audio(url, path)
    video_id = extract_video_id(url)
    new_audio_file = os.path.join(os.path.dirname(audio_file), video_id + '.mp4')
    print(f"audio_file:{audio_file}, video_id:{video_id}, new_audio_file:{new_audio_file}")
    os.rename(audio_file, new_audio_file)
    wav_audio_file = convert_audio_to_wav(new_audio_file)
    basename = os.path.basename(wav_audio_file)
    basename_noext = basename.split('.')[0]
    basename_noext = basename_noext + '_mono.' + basename.split('.')[1]
    mono_file = os.path.join(os.path.dirname(wav_audio_file),basename_noext)
    convert_stereo_to_mono(wav_audio_file,mono_file)
    upload_blob('my_speech_test',mono_file,basename_noext)
    gcs_uri = f"gs://my_speech_test/{basename_noext}"
    transcribed_file = os.path.join(os.path.dirname(wav_audio_file), video_id + '.txt')
    transcribe_gcs(gcs_uri, transcribed_file)
    delete_blob('my_speech_test',basename_noext)
    delete_local_files(os.path.dirname(wav_audio_file))

if __name__=="__main__":
    url = 'https://www.youtube.com/watch?v=GM-G4UDIwqU&t=434s'
    #url = 'https://www.youtube.com/watch?v=HUldZJ3KsIA'
    script_dir = os.path.dirname(os.path.abspath(__file__))
    audio_folder = 'test_audio/'
    os.makedirs(os.path.join(script_dir, audio_folder), exist_ok=True)
    transcribe_youtube_review(url,os.path.join(script_dir, audio_folder))