import os
import glob
from .collate_test_conditions import collate_multiple_prompt_responses
import pandas as pd
from .get_page_metadata import fetch_key_metadata
from collections import defaultdict

def extract_video_id_from_folder_path(folder_path):
    # Strip trailing slashes (if any)
    folder_path = folder_path.rstrip('/')

    # Extract the deepest level folder name
    deepest_folder_name = folder_path.split('/')[-1]

    # Split by the first hyphen
    parts = deepest_folder_name.split('-', 1)

    if len(parts) > 1:
        return parts[0], parts[1]
    else:
        return None, None

def gpt_wrapper_for_youtube(benchmark_cutoff=6):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    video_reviews_subfolder = 'testing/tmp/video_results/'
    video_reviews_folder = os.path.join(script_dir, video_reviews_subfolder)

    lookup_spreadsheet_subfolder = 'testing/'
    lookup_spreadsheet_folder = os.path.join(script_dir, lookup_spreadsheet_subfolder)

    video_benchmark_df_metadata_file = 'video_benchmark_metadata.xlsx'
    video_benchmark_df_metadata_df = pd.read_excel(os.path.join(lookup_spreadsheet_folder,video_benchmark_df_metadata_file),
                                                 sheet_name="VideoBenchmarks",engine='openpyxl')

    # List all entries in the directory
    entries = os.listdir(video_reviews_folder)
    #print(f"entries are:{entries}")
    individual_video_folders = [os.path.join(video_reviews_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(video_reviews_folder, entry))]

    #print(f"individual_video_folders are at:{individual_video_folders}")

    channel_count = defaultdict(int)

    for individual_video_folder in individual_video_folders:

        df_condition = video_benchmark_df_metadata_df['Folder'] == individual_video_folder
        query_gpt = (video_benchmark_df_metadata_df.loc[df_condition, 'NumGoodBenchmarks'] >= benchmark_cutoff).item()

        # Pattern to match files ending with '-test.csv'
        pattern = os.path.join(individual_video_folder, '*-test.csv')
        test_csv_files = glob.glob(pattern)
        for file_path in test_csv_files:
            os.remove(file_path)
            print(f'Removed: {file_path}')

        if query_gpt:
            channel, video_id = extract_video_id_from_folder_path(individual_video_folder)
            channel_count[channel] += 1

            transcribed_review_file = os.path.join(individual_video_folder,f'{video_id}.txt')

            print(f"transcript file:{transcribed_review_file}")

            try:
                with open(transcribed_review_file, 'r') as file:
                    transcribed_review = file.read()

                if len(transcribed_review) == 0:
                    continue

                gpt_response = collate_multiple_prompt_responses(transcribed_review)
                df = pd.DataFrame(list(gpt_response.items()), columns=['Attribute', 'Value'])
                youtube_url = f'https://www.youtube.com/watch?v={video_id}'
                metadata = fetch_key_metadata(youtube_url,type='video')
                df2 = pd.DataFrame(list(metadata.items()), columns=['Attribute', 'Value'])
                df_concatenated = pd.concat([df2, df], axis=0, ignore_index=True)

                if channel_count[channel] == 1:
                    channel_string = channel
                else:
                    channel_string = f'{channel}_{channel_count[channel]}'

                df_concatenated.to_csv(os.path.join(individual_video_folder,f'{channel_string}-test.csv'),
                                                    sep =',', index = False, header=True, encoding='utf-8')

            except FileNotFoundError:
                print(f"The file {transcribed_review_file} does not exist.")