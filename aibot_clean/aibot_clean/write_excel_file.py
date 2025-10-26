import os
from openpyxl import load_workbook
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd
import numpy as np

def write_df_to_excel(df, file_name, sheet_name, start_row, start_column):

    script_dir = os.path.dirname(os.path.abspath(__file__))
    #file_name = 'CompetitiveSummary_Kartik.xlsx'
    excel_file = os.path.join(script_dir, file_name)

    # Load the workbook, and create a new one if it doesn't exist
    try:
        workbook = load_workbook(excel_file)
    except FileNotFoundError:
        from openpyxl import Workbook
        workbook = Workbook()
        workbook.save(excel_file)
        workbook = load_workbook(excel_file)

    if sheet_name in workbook.sheetnames:
        worksheet = workbook[sheet_name]
    else:
        worksheet = workbook.create_sheet(sheet_name)

    # Convert DataFrame to rows and write to the specified range
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), start_row):
        for c_idx, value in enumerate(row, start_column):
            worksheet.cell(row=r_idx, column=c_idx, value=value)

    # Save the workbook
    workbook.save(excel_file)

if __name__=="__main__":
    rows, cols = 5, 4
    # Generate a random 2D NumPy array
    random_matrix = np.random.rand(rows, cols)
    # Convert the NumPy array to a DataFrame
    df = pd.DataFrame(random_matrix, columns=[f'Column_{i + 1}' for i in range(cols)])
    start_row, start_col = 2, 1
    write_df_to_excel(df,'Third Sheet', start_row, start_col)