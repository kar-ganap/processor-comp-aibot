import re
from .convert_image_to_text import image_to_text

def check_contains_Intel_AMD(formatted_list):

    found_intel = False
    found_amd = False

    for string in formatted_list:
        # Convert string to lowercase for case-insensitive comparison
        lower_string = string.lower()

        # Check if the string starts with 'intel'
        if lower_string.startswith('intel') or 'core' in lower_string:
            found_intel = True
        # Check if the string starts with 'amd'
        if lower_string.startswith('amd') or 'ryzen' in lower_string:
            found_amd = True
        # If both conditions are met, no need to continue checking
        if found_intel and found_amd:
            return True

    # Return False if either or both conditions aren't met
    return False

def find_better_and_preceding_word(formatted_list):
    lower_words = set(["lower", "smaller", "fewer", "lesser", "less"])
    higher_words = set(["higher", "larger", "bigger", "greater", "more"])
    index_of_better = -1
    preceding_word_value = 'U'  # Default value
    context_before_word = ""

    for index, string in enumerate(formatted_list):
        lower_string = string.lower()  # Convert to lowercase for case-insensitive comparison
        if "better" in lower_string:
            index_of_better = index
            # Find the substring before 'better', handling potential brackets
            before_better = lower_string.split("better")[0]
            # context_before_word = before_better.strip(" ([{}])")
            words = before_better.split()  # Split the substring into words

            # Iterate through words in reverse to check the preceding words first
            for i, word in enumerate(reversed(words), 1):
                stripped_word = word.strip("([{}])")  # Strip common punctuation

                if stripped_word in lower_words or stripped_word in higher_words:
                    preceding_word_value = 'L' if stripped_word in lower_words else 'H'
                    # Reconstruct the context by joining words up to the found word
                    context_before_word = ' '.join(words[:-i])
                    break

            break

    return preceding_word_value, index_of_better, context_before_word.strip()

def determine_benchmark(benchmark_string):
    pattern = re.compile(r'(\()?(\bCPU\b|\bGPU\b|\bNPU\b)')
    match = pattern.search(benchmark_string)

    if match:
        if match.group(1):
            preceding_text = benchmark_string[:match.start(1)]  # The part of the string before the keyword
        else:
            preceding_text = benchmark_string
        keyword = match.group(2)  # The matched keyword ('CPU', 'GPU', or 'NPU')
    else:
        keyword = "Unknown"
        preceding_text = benchmark_string  # The entire input string if no keyword is found

    return keyword, preceding_text.strip()

def determine_hinge_and_hang(formatted_list):
    left_hinge = []
    right_hanging = []
    for i,string in enumerate(formatted_list):
        words = string.split()
        if len(words) > 0 and (words[0].lower() in ['intel', 'amd'] or
                               words[0].lower() in ['core', 'ryzen'] or
                               (len(words) > 1 and words[1].lower() in ['core', 'ryzen'])):
            left_hinge.append(i)
        try:
            number = float(words[-1])
            if len(words)==1:
                right_hanging.append(i)
        except ValueError:
            continue
    return set(left_hinge), set(right_hanging)

def parse_numerical_info_from_barplot(formatted_list):
    results = []
    l_hinge, r_hang = determine_hinge_and_hang(formatted_list)
    matching_hang = 0
    #print(f"left_hinge:{l_hinge},right_hang:{r_hang}")
    if not r_hang:
        for i, string in enumerate(formatted_list):
            # Split the string into words
            words = string.split()
            #print(f"{i+1}th string is:{string}")
            # Check if the first word matches 'Intel' or 'AMD' (case-insensitive)
            if len(words) > 0 and (words[0].lower() in ['intel', 'amd'] or
                                   words[0].lower() in ['core', 'ryzen'] or
                                   (len(words)>1 and words[1].lower() in ['core', 'ryzen'])):
                # Try to convert the last word into a float or int
                try:
                    number = float(words[-1])  # This will work for both float and int values
                    # Identify the part of the string to extract
                    # Search for the opening bracket or use the whole string if not found, excluding the last word
                    match = re.search(r'\(', string)
                    if match:
                        part = string[:match.start()].rstrip()
                    else:
                        part = ' '.join(words[:-1]).rstrip()
                    results.append((part, number))
                except ValueError:
                    try:
                        # Remove commas and try to convert again
                        number = float(words[-1].replace(',', ''))
                        match = re.search(r'\(', string)
                        if match:
                            part = string[:match.start()].rstrip()
                        else:
                            part = ' '.join(words[:-1]).rstrip()
                        results.append((part, number))
                    except ValueError:
                        # Handle cases where the input_string is not a valid number
                        continue
    else:
        for i,string in enumerate(formatted_list):
            words = string.split()
            if i in r_hang:
                matching_hang = float(words[-1])
                #print(f"matching_hang:{matching_hang}, i:{i}")
            elif i in l_hinge:
                #print(f"left hinge is: {i}")
                match = re.search(r'\(', string)
                if match:
                    part = string[:match.start()].rstrip()
                else:
                    part = ' '.join(words).rstrip()
                results.append((part, matching_hang))

    #print(f"results of parsing:{results}")
    return results

def filter_relevant_results(results, intel_processors, amd_processors):
    #print(f"results before filtering:{results}")

    lower_set1 = {elem.lower() for elem in intel_processors}
    lower_set2 = {elem.lower() for elem in amd_processors}

    # Use a list comprehension to filter tuples
    relevant_results = [tpl for tpl in results
                     if tpl[0].lower() in lower_set1 or
                     tpl[0].lower() in lower_set2]

    return relevant_results

def benchmarking_wrapper(img_resource, intel_processors, amd_processors, json_creds):
    formatted_list = image_to_text(img_resource, json_creds)
    if formatted_list:
        competitive_analysis = check_contains_Intel_AMD(formatted_list)
    else:
        competitive_analysis = False
    benchmark, proc_type, metric_type, results, context = None, None, None, None, None
    if competitive_analysis:
        results = filter_relevant_results(parse_numerical_info_from_barplot(formatted_list),
                                          set(['Intel ' + proc for proc in intel_processors]),
                                          set(['AMD ' + proc for proc in amd_processors]))
        if results:
            metric_type,index_better,context = find_better_and_preceding_word(formatted_list)
            proc_type, benchmark = determine_benchmark(formatted_list[max(0,index_better-1)])
            benchmark = re.sub(r'\($', '', benchmark).strip()
            context = re.sub(r'\($', '', context).strip().title()
    return competitive_analysis, benchmark, proc_type, metric_type, results, context

if __name__=="__main__":
    cloud_credentials_json = '/Users/gkartik/aibot-413801-a9f5d559eb28.json'
    #img_resource = 'https://images.anandtech.com/graphs/graph21084/133970.png'
    #img_resource = '/Users/gkartik/Downloads/aibot/test_video_frames2/Frame_at_600.00_seconds.JPEG'
    img_resource = '/Users/gkartik/Downloads/aibot/test_images/133997.JPEG'
    intel_processors = ['Core i9-14900K']
    amd_processors = ['Ryzen 9 7950X3D']

    formatted_list = image_to_text(img_resource,cloud_credentials_json)
    competitive_analysis = check_contains_Intel_AMD(formatted_list)
    print(f"formatted_list:{formatted_list}")
    print(f"competitive_analysis: {competitive_analysis}")

    if competitive_analysis:
        results = filter_relevant_results(parse_numerical_info_from_barplot(formatted_list),
                                set(['Intel ' + proc for proc in intel_processors]),
                                set(['AMD ' + proc for proc in amd_processors]))
        if results:
            high_or_low,index_better,context = find_better_and_preceding_word(formatted_list)
            proc_type, benchmark_name = determine_benchmark(formatted_list[max(0,index_better-1)])
            print(results)
            benchmark_name = re.sub(r'\($', '', benchmark_name)
            print(f"Benchmark is:{benchmark_name.strip()}")
            print(f"Benchmark relevant for: {proc_type}")
            print(f"Metric high/low is: {high_or_low}")
            context = re.sub(r'\($', '', context)
            print(f"Context is: {context.strip().title()}")