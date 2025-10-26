import os
from .barplot_prediction_after_training import predict_barplots

def classify_web_images_for_barpots():
    # Get project root directory (two levels up from src/aibot/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))

    # Model is now in data/models/
    model_path = os.path.join(project_root, 'data', 'models', 'barplot_prediction.hdf5')

    # Results are in testing/tmp/web_results/
    images_folder = os.path.join(project_root, 'testing', 'tmp', 'web_results')

    entries = os.listdir(images_folder)
    #print(f"entries are:{entries}")
    individual_result_image_folders = [os.path.join(images_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(images_folder, entry))]

    for individual_result_image_folder in individual_result_image_folders:
        print(f"current result being processed:{individual_result_image_folder}")
        scraped_images_path = os.path.join(individual_result_image_folder, 'images/')
        os.makedirs(scraped_images_path, exist_ok=True)
        if os.listdir(scraped_images_path):
            predict_barplots(model_path,scraped_images_path)
