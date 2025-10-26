from .get_relevant_webpages import fetch_review_URLs_web
from .write_excel_file import write_df_to_excel
import pandas as pd
import os

#intel_processors = ['Core i9-14900K','Core i9-13900K','Core i7-13700K','Core i5-14600K']
#amd_processors = ['Ryzen 9 7950X', 'Ryzen 7 7800X3D', 'Ryzen 5 7600X']

def search_web_for_intel_amd_processors(intel_processors,amd_processors):
    web_results= fetch_review_URLs_web(intel_processors,amd_processors)
    df_web = pd.DataFrame(list(web_results), columns=['Title','Link'])
    #df_video = pd.DataFrame(video_results,columns=['Title','Link'])

    file_name = 'SearchResults_Web.xlsx'
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_subdir = 'testing/'
    test_dir = os.path.join(current_dir,test_subdir)
    os.makedirs(test_dir,exist_ok=True)
    full_file_name = os.path.join(test_dir,file_name)
    write_df_to_excel(df_web,full_file_name,"Web",1,1)
    #write_df_to_excel(df_video,full_file_name,"Video",1,1)

