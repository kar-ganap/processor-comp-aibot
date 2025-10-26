import openpyxl
import os
import pandas as pd

from .write_excel_file import write_df_to_excel

def delete_sheet_from_workbook(file_path, sheet_name):
    try:
        wb = openpyxl.load_workbook(file_path)
        if sheet_name in wb.sheetnames:
            sheet = wb[sheet_name]
            wb.remove(sheet)
            wb.save(file_path)
            print(f"'{sheet_name}' has been deleted from the workbook.")
        else:
            print(f"No sheet named '{sheet_name}' found in the workbook.")
    except Exception as e:
        print(f"An error occurred: {e}")

def write_final_xlsx(output_filename):
    #output_filename = "CompetitiveAnalysisSummary_KartikGanapathi.xlsx"
    script_dir = os.path.dirname(os.path.abspath(__file__))
    final_results_sorted_filename = 'testing/Final_Results_Collated_Sorted.csv'
    full_final_results_sorted_filename = os.path.join(script_dir,final_results_sorted_filename)
    full_output_filename = os.path.join(script_dir,output_filename)

    df = pd.read_csv(full_final_results_sorted_filename)

    for i,row in df.iterrows():
        test_df = pd.read_csv(row['Path to Test'])
        benchmark_df = pd.read_csv(row['Path to Benchmark'])
        sheet = row['Domain/Channel']
        start_row_for_benchmark = 1 + test_df.shape[0] + 1
        write_df_to_excel(test_df,full_output_filename,sheet_name=sheet,start_row=1,start_column=1)
        write_df_to_excel(benchmark_df,full_output_filename,sheet_name=sheet,start_row=start_row_for_benchmark,start_column=1)

    delete_sheet_from_workbook(full_output_filename, sheet_name="Sheet")