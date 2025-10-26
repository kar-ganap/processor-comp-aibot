from pytube import YouTube
from moviepy.editor import VideoFileClip, ImageClip
from PIL import Image
import os

def download_video(url, path='videos/'):
    yt = YouTube(url)
    video = yt.streams.filter(file_extension='mp4').first()
    filename = video.download(output_path=path)
    return filename

def extract_frames(url, video_path, output_folder, interval=5):

    video_filename = download_video(url,video_path)

    clip = VideoFileClip(video_filename)

    # Calculate the number of frames to skip
    frame_skip = interval * clip.fps  # fps is frames per second

    current_frame = 0
    while current_frame < clip.reader.nframes:
        frame = clip.get_frame(current_frame / clip.fps)
        frame_time = current_frame / clip.fps
        #output_image_path = f"{output_folder}frame_at_{frame_time:.2f}_seconds.png"
        output_image_path = os.path.join(output_folder, f'Frame_at_{frame_time:.2f}_seconds.JPEG')

        img = Image.fromarray(frame)
        img.save(output_image_path, 'JPEG', quality=95)

        #image_clip = ImageClip(frame)
        #image_clip.save_frame(output_image_path)

        current_frame += frame_skip

    clip.close()
    os.remove(video_filename)

if __name__=="__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    url = 'https://www.youtube.com/watch?v=GM-G4UDIwqU&t=434s'
    video_folder = 'test_video/'
    os.makedirs(os.path.join(script_dir, video_folder), exist_ok=True)
    output_folder = 'test_video_frames2/'
    os.makedirs(os.path.join(script_dir, output_folder), exist_ok=True)
    extract_frames(url,os.path.join(script_dir, video_folder), os.path.join(script_dir, output_folder))
