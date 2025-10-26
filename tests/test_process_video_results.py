#print("import: strated")
import pandas as pd
from urllib.parse import urlparse
from write_excel_file import write_df_to_excel
import os
#print("import: 6")

from openpyxl import load_workbook
from get_page_metadata import extract_video_id
#print("import: 10")

from convert_speech_to_text import transcribe_youtube_review
#print("import: 13")

from extract_frames_from_video import extract_frames
#print("import: 16")

#from test_process_web_results import determine_last_tracking_sheet_num
#print("import: 19")


file_path = 'testing/SearchResults_YTVideos_sorted.xlsx'
#print("start")
df = pd.read_excel(file_path, sheet_name='YTVideosSorted',usecols='B:C',skiprows=0, engine='openpyxl')
#print("Read YT spreadsheet into df")

tracking_sheet_columns = ['Landing URL', 'Folder', 'Channel']
tracking_sheet_df = pd.DataFrame(columns=tracking_sheet_columns)
tracking_sheet_rows = []

current_dir = os.path.dirname(os.path.abspath(__file__))
processing_subdir = 'testing/tmp/video_results/'
processing_dir = os.path.join(current_dir,processing_subdir)
os.makedirs(processing_dir, exist_ok=True)
print("Created dir for video_results processing")

for index, row in df.iterrows():
    if index >= 54:
        print(f"In df.iterrows at index:{index}")
        video_id = extract_video_id(row['Link'])
        print(f"Video ID is: {video_id}")
        subfolder_name = row['Channel'] + '-' + video_id
        new_tracking_sheet_row = {
            'Landing URL': row['Link'],
            'Folder': subfolder_name,
            'Domain': row['Channel']
        }
        tracking_sheet_rows.append(new_tracking_sheet_row)

        os.makedirs(os.path.join(processing_dir, subfolder_name), exist_ok=True)
        print(f"Successfully made folder for this video")
        full_path_to_transcript = os.path.join(processing_dir, subfolder_name)

        # Process text review
        transcribe_youtube_review(row['Link'],full_path_to_transcript)

        # Process images on this particular review
        images_subfolder = os.path.join(processing_dir,os.path.join(subfolder_name,'images/'))
        os.makedirs(images_subfolder, exist_ok=True)

        extract_frames(row['Link'], full_path_to_transcript, images_subfolder)


new_rows_df = pd.DataFrame.from_records(tracking_sheet_rows)
tracking_sheet_df = pd.concat([tracking_sheet_df, new_rows_df], ignore_index=True)

# Modify Domain column to make it a unique identifier that can be used for sheet name later
tracking_sheet_df['Occurrence'] = tracking_sheet_df.groupby('Channel').cumcount() + 1
tracking_sheet_df['Channel'] = tracking_sheet_df.apply(lambda row: f"{row['Channel']}_{row['Occurrence']}" if row['Occurrence'] > 1 else row['Channel'], axis=1)
tracking_sheet_df.drop(columns=['Occurrence'], inplace=True)

tracking_sheet_filename = 'testing/YTVideoResults_TrackingSheet.xlsx'
#n = determine_last_tracking_sheet_num(tracking_sheet_filename)
write_df_to_excel(tracking_sheet_df,tracking_sheet_filename, f'TrackingSheet{0+1}', 1, 1)