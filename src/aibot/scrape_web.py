import pandas as pd
from urllib.parse import urlparse
from .write_excel_file import write_df_to_excel
from .get_related_URLs import get_review_BFS
import os
from .get_text_in_reviews import get_full_review_text
from .get_static_images import get_all_static_images, save_all_images_as_jpeg
from openpyxl import load_workbook
import signal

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

def determine_last_tracking_sheet_num(file_path):
    if not os.path.exists(file_path):
        return 0

    workbook = load_workbook(file_path)

    # List to store numbers extracted from sheet names
    tracking_numbers = []

    for sheet_name in workbook.sheetnames:
        if sheet_name.startswith('TrackingSheet'):
            try:
                number = int(sheet_name[len('TrackingSheet'):])
                tracking_numbers.append(number)
            except ValueError:
                # If conversion fails, the sheet name doesn't end with a number, so ignore it
                pass
    return max(tracking_numbers)

def outer_timeout_handler(num, stack):
    raise Exception("Outer loop exception")

def scrape_web_with_timeout():
    file_path = 'testing/SearchResults_Web_sorted.xlsx'
    df = pd.read_excel(file_path, sheet_name='WebSorted',usecols='B:C',skiprows=0, engine='openpyxl')
    visited = set()
    tracking_sheet_columns = ['Landing URL', 'Folder', 'Neighboring URLs', 'Domain']
    tracking_sheet_df = pd.DataFrame(columns=tracking_sheet_columns)
    tracking_sheet_rows = []

    current_dir = os.path.dirname(os.path.abspath(__file__))
    processing_subdir = 'testing/tmp/web_results/'
    processing_dir = os.path.join(current_dir,processing_subdir)
    os.makedirs(processing_dir, exist_ok=True)

    for index, row in df.iterrows():
        signal.signal(signal.SIGALRM, outer_timeout_handler)
        signal.alarm(900)
        try:
            if row['Link'] not in visited:
                # Prepare entries to the tracking sheet
                subfolder_name = row['Domain'] + create_unique_folder_name_from_URL(row['Link'])
                children = get_review_BFS(row['Link'])
                # Update visited
                visited.add(row['Link'])
                visited.update(children)
                # Add to the tracking sheet
                new_tracking_sheet_row = {
                    'Landing URL': row['Link'],
                    'Folder' : subfolder_name,
                    'Neighboring URLs': children,
                    'Domain' : row['Domain']
                }
                tracking_sheet_rows.append(new_tracking_sheet_row)
                # Process text review
                full_review_text = get_full_review_text(row['Link'])
                os.makedirs(os.path.join(processing_dir,subfolder_name),exist_ok=True)
                text_file_name = os.path.join(processing_dir,os.path.join(subfolder_name,'full_review.txt'))
                with open(text_file_name, 'w') as file:
                    file.write(full_review_text)
                # Process images on this particular review
                images_subfolder = os.path.join(processing_dir,os.path.join(subfolder_name,'images/'))
                os.makedirs(images_subfolder, exist_ok=True)

                all_image_urls = set()
                for child in children:
                    all_image_urls.update(get_all_static_images(child))
                for image_url in all_image_urls:
                    save_all_images_as_jpeg(image_url,images_subfolder)
        except Exception as e:
            if e == 'Outer loop exception':
                print("Alarm", row, index)
            else:
                print(index, row, e)
        finally:
            signal.alarm(0)

    new_rows_df = pd.DataFrame.from_records(tracking_sheet_rows)
    tracking_sheet_df = pd.concat([tracking_sheet_df, new_rows_df], ignore_index=True)

    # Modify Domain column to make it a unique identifier that can be used for sheet name later
    tracking_sheet_df['Occurrence'] = tracking_sheet_df.groupby('Domain').cumcount() + 1
    tracking_sheet_df['Domain'] = tracking_sheet_df.apply(lambda row: f"{row['Domain']}_{row['Occurrence']}" if row['Occurrence'] > 1 else row['Domain'], axis=1)
    tracking_sheet_df.drop(columns=['Occurrence'], inplace=True)

    tracking_sheet_filename = 'testing/WebResults_TrackingSheet.xlsx'
    n = determine_last_tracking_sheet_num(tracking_sheet_filename)
    write_df_to_excel(tracking_sheet_df,tracking_sheet_filename, f'TrackingSheet{n+1}', 1, 1)