import pandas as pd
from .write_excel_file import write_df_to_excel
import os
from .get_page_metadata import fetch_key_metadata
from .get_relevant_webpages import video_product_relevance
from .get_responses_test_conditions import video_description_summary

def relevance_in_description(description):
    return video_product_relevance(video_description_summary(description))

def extract_channel_title_and_description(url):
    key_metadata = fetch_key_metadata(url,type='video',description_needed=True)
    #print(f"Channel is:{key_metadata['Website']}")
    return (key_metadata['Website'], key_metadata['Title'], key_metadata['Description'])

def sort_preferred_channels_youtube(preferred_channels):
    #preferred_channels = ['Dave2D','Hardware Canucks','Just Josh','Matthew Moniz']

    script_dir = os.path.dirname(os.path.abspath(__file__))
    testing_subfolder = 'testing/'
    os.makedirs(os.path.join(script_dir, testing_subfolder), exist_ok=True)
    testing_folder = os.path.join(script_dir, testing_subfolder)

    file_name = 'SearchResults_YTVideos.xlsx'
    full_file_path = os.path.join(testing_folder, file_name)
    # Read the Excel file with specific columns and rows
    df = pd.read_excel(full_file_path, sheet_name='YTVideos',usecols='A:B',skiprows=0, engine='openpyxl')

    # Apply a function and store the result
    temp_result = df['Link'].apply(extract_channel_title_and_description)

    # Manually split the result into multiple columns and assign back to the original DataFrame
    df['Channel'] = temp_result.apply(lambda x: x[0])
    df['Title'] = temp_result.apply(lambda x: x[1])
    df['Description'] = temp_result.apply(lambda x: x[2])

    #df[['Channel', 'Title', 'Description']] = df['Link'].apply(extract_channel_title_and_description,result_type='expand')
    condition1 = df['Title'].apply(video_product_relevance)
    filtered_df = df[condition1]
    remaining_df = df[~(condition1)]
    condition2 = remaining_df['Description'].apply(relevance_in_description)
    costly_filtered_df = remaining_df[condition2]

    final_filtered_df = pd.concat([filtered_df, costly_filtered_df])

    # Map domains to priorities
    domain_priority = {domain: i for i, domain in enumerate(preferred_channels, start=1)}
    max_priority = len(preferred_channels) + 1  # Default priority for non-preferred domains
    final_filtered_df['Priority'] = final_filtered_df['Channel'].apply(lambda x: domain_priority.get(x, max_priority))

    # Sort by Priority first, then by Name
    final_filtered_df.sort_values(by=['Priority'],inplace=True)
    final_filtered_df.drop_duplicates(subset=['Link'], keep='first',inplace=True)

    # Drop the helper columns if they are no longer needed
    #df_final = df_sorted.drop(columns=['Domain', 'Priority'])

    file_name_2 = 'SearchResults_YTVideos_sorted.xlsx'
    full_file_path_2 = os.path.join(testing_folder, file_name_2)
    write_df_to_excel(final_filtered_df, full_file_path_2, sheet_name="YTVideosSorted", start_row=1,start_column=1)


