import argparse

from .web_search import search_web_for_intel_amd_processors
from .video_search import search_youtube_for_intel_amd_processors
from .prioritize_web_scrape_domains import sort_preferred_domains_web
from .prioritize_video_scrape_domains import sort_preferred_channels_youtube
from .scrape_web import scrape_web_with_timeout
from .process_videos import scrape_transcribe_and_sample_frames_youtube
from .model_precision_recall_spotcheck import eval_pr_finetuned_model_predictions
from .barplot_on_web import classify_web_images_for_barpots
from .barplot_on_videoframe import classify_barplots_on_youtube_frames
from .summarize_benchmarks_web import summarize_individual_webreview_benchmarks
from .summarize_benchmarks_video import summarize_individual_youtubereview_benchmarks
from .useful_benchmark_identify_video import cleanup_duplicates_identify_useful_benchmarks_video
from .useful_benchmark_identify_web import identify_useful_benchmarks_web
from .gpt_wrapper_web import gpt_wrapper_for_web
from .gpt_wrapper_video import gpt_wrapper_for_youtube
from .prepare_meta_spreadsheet_for_finalresults import prepare_meta_spreadsheet
from .final_spreadsheet_write import write_final_xlsx
from .cleanup import cleanup_everything

def aibot():
    parser = argparse.ArgumentParser()
    parser.add_argument('--xls-name', type=str,required=False, default='CompetitiveAnalysisSummary_KartikGanapathi.xlsx',
                        help='Output spreadsheet')
    parser.add_argument('--num-benchmarks', type=int, required=False, default=6,
                        help='Min. #benchmarks needed to be present in a review to be included')

    args = parser.parse_args()
    output_filename = args.xls_name
    benchmark_cutoff = args.num_benchmarks

    intel_processors = ['Core i9-14900K','Core i9-13900K','Core i7-13700K','Core i5-14600K']
    amd_processors = ['Ryzen 9 7950X', 'Ryzen 7 7800X3D', 'Ryzen 5 7600X']
    preferred_channels = ['Dave2D','Hardware Canucks','Just Josh','Matthew Moniz']
    preferred_domains = ['anandtech','tomshardware','pcmag','digitaltrends','notebookcheck','pcworld','computerbase']

    search_web_for_intel_amd_processors(intel_processors,amd_processors)
    search_youtube_for_intel_amd_processors(intel_processors,amd_processors)
    sort_preferred_domains_web(preferred_domains)
    sort_preferred_channels_youtube(preferred_channels)
    scrape_web_with_timeout()
    scrape_transcribe_and_sample_frames_youtube()
    eval_pr_finetuned_model_predictions()
    classify_web_images_for_barpots()
    classify_barplots_on_youtube_frames()
    json_creds = 'aibot-413801-a9f5d559eb28.json'
    summarize_individual_webreview_benchmarks(intel_processors,amd_processors,json_creds)
    summarize_individual_youtubereview_benchmarks(intel_processors,amd_processors,json_creds)
    cleanup_duplicates_identify_useful_benchmarks_video()
    identify_useful_benchmarks_web()
    gpt_wrapper_for_web(benchmark_cutoff)
    gpt_wrapper_for_youtube(benchmark_cutoff)
    prepare_meta_spreadsheet(benchmark_cutoff)
    write_final_xlsx(output_filename)
    cleanup_everything()

if __name__=="__main__":
    aibot()














