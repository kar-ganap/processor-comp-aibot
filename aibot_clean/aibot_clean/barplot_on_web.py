import os
from .barplot_prediction_after_training import predict_barplots

def classify_web_images_for_barpots():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_weights = 'barplot_prediction.hdf5'
    model_path = os.path.join(script_dir, model_weights)
    images_subfolder = 'testing/tmp/web_results/'
    images_folder = os.path.join(script_dir, images_subfolder)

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
