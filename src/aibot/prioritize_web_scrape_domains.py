import pandas as pd
from .write_excel_file import write_df_to_excel
from .get_relevant_webpages import extract_domain
import os

def sort_preferred_domains_web(preferred_domains):
    #preferred_domains = ['anandtech','tomshardware','pcmag','digitaltrends','notebookcheck',
     #                    'pcworld','computerbase']

    script_dir = os.path.dirname(os.path.abspath(__file__))
    testing_subfolder = 'testing/'
    os.makedirs(os.path.join(script_dir, testing_subfolder), exist_ok=True)
    testing_folder = os.path.join(script_dir, testing_subfolder)

    file_name = 'SearchResults_Web.xlsx'
    full_file_path = os.path.join(testing_folder, file_name)
    # Read the Excel file with specific columns and rows
    df = pd.read_excel(full_file_path, sheet_name='Web',usecols='A:B',skiprows=0, engine='openpyxl')

    df['Domain'] = df['Link'].apply(extract_domain)
    # Map domains to priorities
    domain_priority = {domain: i for i, domain in enumerate(preferred_domains, start=1)}
    max_priority = len(preferred_domains) + 1  # Default priority for non-preferred domains
    df['Priority'] = df['Domain'].apply(lambda x: domain_priority.get(x, max_priority))

    # Sort by Priority first, then by Name
    df.sort_values(by=['Priority', 'Link'],inplace=True)
    df.drop_duplicates(subset=['Link'], keep='first',inplace=True)

    # Drop the helper columns if they are no longer needed
    #df_final = df_sorted.drop(columns=['Domain', 'Priority'])

    file_name_2 = 'SearchResults_Web_sorted.xlsx'
    full_file_path_2 = os.path.join(testing_folder, file_name_2)
    write_df_to_excel(df,full_file_path_2,sheet_name="WebSorted",start_row=1,start_column=1)

#preferred_channels = ['Dave2D','Hardware Canucks','Just Josh','Matthew Moniz']
