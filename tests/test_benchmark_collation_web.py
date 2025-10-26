import os
from collate_benchmark_comparisons import collate_multiple_benchmarks
from collections import defaultdict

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

intel_processors = ['Core i9-14900K','Core i9-13900K','Core i7-13700K','Core i5-14600K']
amd_processors = ['Ryzen 9 7950X', 'Ryzen 7 7800X3D', 'Ryzen 5 7600X']
json_creds = '/Users/gkartik/aibot-413801-a9f5d559eb28.json'

script_dir = os.path.dirname(os.path.abspath(__file__))
web_reviews_subfolder = 'testing/tmp/web_results_aws_collated/'
web_reviews_folder = os.path.join(script_dir, web_reviews_subfolder)

# List all entries in the directory
entries = os.listdir(web_reviews_folder)
#print(f"entries are:{entries}")
individual_web_folders = [os.path.join(web_reviews_folder, entry) for entry in entries
                            if os.path.isdir(os.path.join(web_reviews_folder, entry))]

domain_count = defaultdict(int)

for individual_web_folder in individual_web_folders:

    print(f"current result is:{individual_web_folder}")

    domain, url_specific = extract_domain_from_folder_path(individual_web_folder)
    domain_count[domain] += 1

    if domain_count[domain] == 1:
        domain_string = domain
    else:
        domain_string = f'{domain}_{domain_count[domain]}'

    barplots_path = os.path.join(individual_web_folder, 'images/barplots/')
    os.makedirs(barplots_path, exist_ok=True)
    benchmark_df = collate_multiple_benchmarks(barplots_path,intel_processors,amd_processors,json_creds)

    benchmark_df.to_csv(os.path.join(individual_web_folder, f'{domain_string}-benchmark.csv'),
                           sep=',', index=False, header=True, encoding='utf-8')