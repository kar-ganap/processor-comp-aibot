from .extract_benchmarking_info import benchmarking_wrapper
import glob
import os
import pandas as pd

def create_dict(benchmark, proc_type, metric_type, results, context):
    info_dict = {
        'Benchmark': benchmark,
        'Type': proc_type,
        'H/L': metric_type,
        'Metric': context
    }
    for result in results:
        info_dict[result[0]] = result[1]

    return info_dict

def collate_multiple_benchmarks(images_folder, intel_processors, amd_processors, json_creds):
    benchmark_df_columns = ['Benchmark', 'Type', 'Metric', 'H/L']
    benchmark_df = pd.DataFrame(columns=benchmark_df_columns)
    candidate_barplot_files = glob.glob(os.path.join(images_folder, '*.JPEG'))
    rows = []
    for candidate_barplot_file in candidate_barplot_files:
        comp_analysis, \
        benchmark, proc_type, metric_type, \
        results, context = benchmarking_wrapper(candidate_barplot_file,intel_processors,amd_processors,json_creds)
        if results:
            new_row = create_dict(benchmark,proc_type,metric_type,results,context)
            if new_row not in rows:
                rows.append(new_row)

    new_rows_df = pd.DataFrame.from_records(rows)
    benchmark_df = pd.concat([benchmark_df, new_rows_df], ignore_index=True)
    return benchmark_df

if __name__=="__main__":
    intel_processors = ['Core i9-14900K']
    amd_processors = ['Ryzen 9 7950X3D']
    cloud_credentials_json = '/Users/gkartik/aibot-413801-a9f5d559eb28.json'
    script_dir = os.path.dirname(os.path.abspath(__file__))
    images_folder = 'test_video_frames2/barplots/'
    benchmark_df = collate_multiple_benchmarks(os.path.join(script_dir, images_folder),intel_processors,amd_processors,cloud_credentials_json)
    print(benchmark_df)
    print(f"Parsed {benchmark_df.shape[0]} benchmarks")