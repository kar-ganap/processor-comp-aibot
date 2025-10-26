import os
import glob
import pandas as pd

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

def prepare_meta_spreadsheet(benchmark_cutoff=6):
    script_dir = os.path.dirname(os.path.abspath(__file__))

    video_benchmark_df_metadata_file = 'video_benchmark_metadata.xlsx'
    web_benchmark_df_metadata_file = 'web_benchmark_metadata.xlsx'
    lookup_spreadsheet_subfolder = 'testing/'
    lookup_spreadsheet_folder = os.path.join(script_dir, lookup_spreadsheet_subfolder)

    video_benchmark_df_metadata = pd.read_excel(os.path.join(lookup_spreadsheet_folder,video_benchmark_df_metadata_file),
                                                sheet_name="VideoBenchmarks",engine='openpyxl')
    web_benchmark_df_metadata = pd.read_excel(os.path.join(lookup_spreadsheet_folder,web_benchmark_df_metadata_file),
                                                sheet_name="WebBenchmarks",engine='openpyxl')

    final_results_sheet_columns = ['NumGoodBenchmarks', 'Path to Benchmark', 'Path to Test', 'Domain/Channel']
    final_results_sheet_df = pd.DataFrame(columns=final_results_sheet_columns)

    rows = []

    for index, row in video_benchmark_df_metadata.iterrows():
        if row['NumGoodBenchmarks'] >= benchmark_cutoff:
            print(f"row folder:{row['Folder']}")
            individual_benchmark_file = glob.glob(row['Folder'] + '/*-benchmark.csv')[0]
            if not glob.glob(row['Folder'] + '/*-test.csv'):
                continue
            individual_test_file = glob.glob(row['Folder'] + '/*-test.csv')[0]
            channel_name = os.path.basename(os.path.normpath(row['Folder'])).split('-',1)[0]
            new_row = {
                'NumGoodBenchmarks': row['NumGoodBenchmarks'],
                'Path to Benchmark': individual_benchmark_file,
                'Path to Test' : individual_test_file,
                'Domain/Channel' : channel_name.title()
            }
            rows.append(new_row)

    for index, row in web_benchmark_df_metadata.iterrows():
        if row['NumGoodBenchmarks'] >= benchmark_cutoff:
            print(f"row folder:{row['Folder']}")
            individual_benchmark_file = glob.glob(row['Folder'] + '/*-benchmark.csv')[0]
            if not glob.glob(row['Folder'] + '/*-test.csv'):
                continue
            individual_test_file = glob.glob(row['Folder'] + '/*-test.csv')[0]
            domain_name = os.path.basename(os.path.normpath(row['Folder'])).split('-',1)[0]
            new_row = {
                'NumGoodBenchmarks': row['NumGoodBenchmarks'],
                'Path to Benchmark': individual_benchmark_file,
                'Path to Test' : individual_test_file,
                'Domain/Channel' : domain_name.title()
            }
            rows.append(new_row)

    rows_df = pd.DataFrame.from_records(rows)
    final_results_sheet_df = pd.concat([final_results_sheet_df, rows_df], ignore_index=True)
    final_results_sheet_df['Occurrence'] = final_results_sheet_df.groupby('Domain/Channel').cumcount() + 1
    final_results_sheet_df['Domain/Channel'] = final_results_sheet_df.apply(lambda row: f"{row['Domain/Channel']}_{row['Occurrence']}" if row['Occurrence'] > 1 else row['Domain/Channel'], axis=1)
    final_results_sheet_df.drop(columns=['Occurrence'], inplace=True)


    final_results_sheet_df.sort_values(by='NumGoodBenchmarks',ascending=False, inplace=True)
    final_results_sheet_df.reset_index(drop=True, inplace=True)

    print(final_results_sheet_df['Path to Benchmark'])
    final_results_sorted_filename = 'Final_Results_Collated_Sorted.csv'
    final_results_sheet_df.to_csv(os.path.join(lookup_spreadsheet_folder, final_results_sorted_filename),
                               sep=',', index=False, header=True, encoding='utf-8')