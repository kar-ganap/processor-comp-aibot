import os
import pandas as pd
import glob
from .write_excel_file import write_df_to_excel

def identify_useful_benchmarks_web():
    web_benchmark_df_metadata_folder = 'testing/'
    web_benchmark_df_metadata_file = 'web_benchmark_metadata.xlsx'
    web_benchmarks_metadata_columns = ['Folder', 'File', 'NoData', 'NumGoodBenchmarks']

    web_benchmarks_df = pd.DataFrame(columns=web_benchmarks_metadata_columns)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    web_reviews_subfolder = 'testing/tmp/web_results/'
    web_reviews_folder = os.path.join(script_dir, web_reviews_subfolder)
    rows = []

    # List all entries in the directory
    entries = os.listdir(web_reviews_folder)
    #print(f"entries are:{entries}")
    individual_web_folders = [os.path.join(web_reviews_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(web_reviews_folder, entry))]

    for individual_web_folder in individual_web_folders:
        individual_benchmark_file = glob.glob(individual_web_folder + '/*-benchmark.csv')[0]
        individual_benchmark_df = pd.read_csv(individual_benchmark_file)
        if not individual_benchmark_df.empty:
            metadata_new_row = {
                'Folder' : individual_web_folder,
                'File' : individual_benchmark_file,
                'NoData': False,
                'NumGoodBenchmarks' : individual_benchmark_df.shape[0]
            }
        else:
            metadata_new_row = {
                'Folder': individual_web_folder,
                'File': individual_benchmark_file,
                'NoData': True,
                'NumGoodBenchmarks': individual_benchmark_df.shape[0]
            }
        rows.append(metadata_new_row)

    rows_df = pd.DataFrame.from_records(rows)
    web_benchmarks_df = pd.concat([web_benchmarks_df, rows_df], ignore_index=True)
    web_benchmarks_df.sort_values(by='NumGoodBenchmarks',ascending=False, inplace=True)
    write_df_to_excel(web_benchmarks_df,
                      os.path.join(os.path.join(script_dir, web_benchmark_df_metadata_folder),web_benchmark_df_metadata_file),
                      "WebBenchmarks",1,1)