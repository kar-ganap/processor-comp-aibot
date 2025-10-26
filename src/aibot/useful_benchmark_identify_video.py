import os
import pandas as pd
import glob
from .write_excel_file import write_df_to_excel

def cleanup_duplicates_identify_useful_benchmarks_video():
    video_benchmark_df_metadata_folder = 'testing/'
    video_benchmark_df_metadata_file = 'video_benchmark_metadata.xlsx'
    video_benchmarks_metadata_columns = ['Folder', 'File', 'NoData', 'NumGoodBenchmarks']

    video_benchmarks_df = pd.DataFrame(columns=video_benchmarks_metadata_columns)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    video_reviews_subfolder = 'testing/tmp/video_results/'
    video_reviews_folder = os.path.join(script_dir, video_reviews_subfolder)
    rows = []

    # List all entries in the directory
    entries = os.listdir(video_reviews_folder)
    #print(f"entries are:{entries}")
    individual_video_folders = [os.path.join(video_reviews_folder, entry) for entry in entries
                                if os.path.isdir(os.path.join(video_reviews_folder, entry))]

    ## clean up duplicates, could be due to higher-than-required sampling of frames, ocr inaccuracies
    for individual_video_folder in individual_video_folders:
        individual_benchmark_file = glob.glob(individual_video_folder + '/*-benchmark.csv')[0]
        individual_benchmark_df = pd.read_csv(individual_benchmark_file)
        if not individual_benchmark_df.empty:
            rows_to_drop = []
            for i in range(len(individual_benchmark_df)):
                for j in range(len(individual_benchmark_df)):
                    if i != j and i not in rows_to_drop and j not in rows_to_drop:
                        is_subset = True
                        row1 = individual_benchmark_df.iloc[i]
                        row2 = individual_benchmark_df.iloc[j]
                        for col in individual_benchmark_df.columns:
                            if pd.notna(row1[col]) and ((row1[col]!=row2[col])):
                                is_subset = False
                                break
                        if is_subset:
                            rows_to_drop.append(i)
                            break
            individual_benchmark_df.drop(rows_to_drop, inplace=True)
            individual_benchmark_df.to_csv(individual_benchmark_file, index=False)
            metadata_new_row = {
                'Folder' : individual_video_folder,
                'File' : individual_benchmark_file,
                'NoData': False,
                'NumGoodBenchmarks' : individual_benchmark_df.shape[0]
            }
        else:
            metadata_new_row = {
                'Folder': individual_video_folder,
                'File': individual_benchmark_file,
                'NoData': True,
                'NumGoodBenchmarks': individual_benchmark_df.shape[0]
            }
        rows.append(metadata_new_row)

    rows_df = pd.DataFrame.from_records(rows)
    video_benchmarks_df = pd.concat([video_benchmarks_df, rows_df], ignore_index=True)
    video_benchmarks_df.sort_values(by='NumGoodBenchmarks',ascending=False, inplace=True)
    write_df_to_excel(video_benchmarks_df,
                      os.path.join(os.path.join(script_dir, video_benchmark_df_metadata_folder),video_benchmark_df_metadata_file),
                      "VideoBenchmarks",1,1)

