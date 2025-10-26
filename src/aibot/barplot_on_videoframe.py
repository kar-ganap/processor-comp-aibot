import os
from .barplot_prediction_after_training import predict_barplots

def classify_barplots_on_youtube_frames():
    # Get project root directory (two levels up from src/aibot/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))

    # Model is now in data/models/
    model_path = os.path.join(project_root, 'data', 'models', 'barplot_prediction.hdf5')

    # Results are in testing/tmp/video_results/
    video_reviews_folder = os.path.join(project_root, 'testing', 'tmp', 'video_results')

    entries = os.listdir(video_reviews_folder)
    #print(f"entries are:{entries}")
    individual_video_folders = [os.path.join(video_reviews_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(video_reviews_folder, entry))]

    for individual_video_folder in individual_video_folders:
        frames_path = os.path.join(individual_video_folder, 'images/')
        os.makedirs(frames_path, exist_ok=True)
        if os.listdir(frames_path):
            predict_barplots(model_path,frames_path)
