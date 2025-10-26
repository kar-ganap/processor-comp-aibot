import os
import glob
from .collate_test_conditions import collate_multiple_prompt_responses
import pandas as pd
from .get_page_metadata import fetch_key_metadata
from collections import defaultdict
from urllib.parse import urlparse
import numpy as np

def create_unique_folder_name_from_URL(url):
    parsed_url = urlparse(url)
    # Combine path, parameters, query, and fragment
    portion_after_domain = parsed_url.path
    if parsed_url.params:
        portion_after_domain += ';' + parsed_url.params
    if parsed_url.query:
        portion_after_domain += '?' + parsed_url.query
    if parsed_url.fragment:
        portion_after_domain += '#' + parsed_url.fragment

    formatted_portion = portion_after_domain.replace('/', '-')
    formatted_portion = formatted_portion.replace('?', '-')
    formatted_portion = formatted_portion.replace('#', '-')
    formatted_portion = formatted_portion.replace(';', '-')

    return formatted_portion

def lookup_url_from_earlier_sorted_results(url_identifier_string, xlsx_file_sorted_results):
    df = pd.read_excel(xlsx_file_sorted_results, sheet_name='WebSorted', usecols='B:B', skiprows=0, engine='openpyxl')
    df['url_identifier'] = df['Link'].apply(create_unique_folder_name_from_URL)
    condition = '-'+url_identifier_string == df['url_identifier']
    return df.loc[condition,'Link'].iloc[0]

def extract_domain_from_folder_path(folder_path):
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

def gpt_wrapper_for_web(benchmark_cutoff=6):
    script_dir = os.path.dirname(os.path.abspath(__file__))

    web_reviews_subfolder = 'testing/tmp/web_results/'
    web_reviews_folder = os.path.join(script_dir, web_reviews_subfolder)
    lookup_spreadsheet_subfolder = 'testing/'
    lookup_spreadsheet_folder = os.path.join(script_dir, lookup_spreadsheet_subfolder)

    web_benchmark_df_metadata_file = 'web_benchmark_metadata.xlsx'
    web_benchmark_df_metadata_df = pd.read_excel(os.path.join(lookup_spreadsheet_folder,web_benchmark_df_metadata_file),
                                                 sheet_name="WebBenchmarks",engine='openpyxl')

    # List all entries in the directory
    entries = os.listdir(web_reviews_folder)
    #print(f"entries are:{entries}")
    individual_web_folders = [os.path.join(web_reviews_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(web_reviews_folder, entry))]

    #print(f"individual_video_folders are at:{individual_video_folders}")

    domain_count = defaultdict(int)

    for i,individual_web_folder in enumerate(individual_web_folders):
        #print(f"current result is:{individual_web_folder}")

        df_condition = web_benchmark_df_metadata_df['Folder'] == individual_web_folder
        query_gpt = (web_benchmark_df_metadata_df.loc[df_condition, 'NumGoodBenchmarks'] >= benchmark_cutoff).item()

        #benchmark_path = web_benchmark_df_metadata_df.loc[web_benchmark_df_metadata_df['Folder'] == individual_web_folder, 'File']

        # Pattern to match files ending with '-test.csv'
        # pattern = os.path.join(individual_web_folder, '*-test.csv')
        # test_csv_files = glob.glob(pattern)
        # for file_path in test_csv_files:
        #     os.remove(file_path)
        #     print(f'Removed: {file_path}')

        if query_gpt:

            domain, url_specific = extract_domain_from_folder_path(individual_web_folder)
            domain_count[domain] += 1
            print(f"domain:{domain},url_specific:{url_specific}")

            if domain_count[domain] == 1:
                domain_string = domain
            else:
                domain_string = f'{domain}_{domain_count[domain]}'

            full_review_file = os.path.join(individual_web_folder,'full_review.txt')

            print(f"full review file:{full_review_file}")

            try:
                with open(full_review_file, 'r') as file:
                    full_review = file.read()

                #print(f"FULL REVIEW IS: {full_review}")

                if len(full_review) == 0:
                    continue

                #print(f"Location of excel file:{os.path.dirname(lookup_spreadsheet_subfolder)}")

                web_url = lookup_url_from_earlier_sorted_results(url_specific,
                                                                 os.path.join(lookup_spreadsheet_folder,
                                                                              'SearchResults_Web_sorted.xlsx'))
                #print(f"url is:{web_url}")
                gpt_response = collate_multiple_prompt_responses(full_review)
                df = pd.DataFrame(list(gpt_response.items()), columns=['Attribute', 'Value'])
                df['Value'] = df['Value'].replace('NA', np.nan)

                metadata = fetch_key_metadata(web_url,type='regular')
                df2 = pd.DataFrame(list(metadata.items()), columns=['Attribute', 'Value'])
                df_concatenated = pd.concat([df2, df], axis=0, ignore_index=True)

                if domain_count[domain] == 1:
                    domain_string = domain
                else:
                    domain_string = f'{domain}_{domain_count[domain]}'

                df_concatenated.to_csv(os.path.join(individual_web_folder,f'{domain_string}-test.csv'),
                                                    sep =',', index = False, header=True, encoding='utf-8')

            except FileNotFoundError:
                print(f"The file {full_review_file} does not exist.")