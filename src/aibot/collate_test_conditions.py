import math
from .get_responses_test_conditions import get_test_conditions_chatgpt
import time
from .get_text_in_reviews import get_full_review_text

def check_response_quality(attribute, response):
    if response == 'NA':
        return False
    if response == '':
        return False
    if response.startswith('Answer is'):
        return False
    if (attribute != 'Tau' and attribute != 'Number of DIMMs') and len(response) < 3:
        return False
    return True

def get_sub_prompts(full_review_text):
    l_full_review = len(full_review_text)
    approx_input_review_tokens = math.ceil(l_full_review / 3)  # a token is roughly 4 chars
    output_completion_tokens = 300  # estimate based on the format expected, previous responses and some margin
    custom_prompt_tokens = 587
    gpt4_token_limit = 8192
    #gpt4_token_limit = 128000
    tokens_available_for_review = gpt4_token_limit - custom_prompt_tokens - output_completion_tokens

    num_of_chunks_to_split = math.ceil(approx_input_review_tokens / tokens_available_for_review)
    substring_size = math.ceil(l_full_review / num_of_chunks_to_split)
    return [full_review_text[i:i + substring_size] for i in range(0, l_full_review, substring_size)]

def collate_multiple_prompt_responses(full_review_text):
    response = {
        'Data collected by': 'NA',
        'Processor Base Power (PL1)': 'NA',
        'Maximum Turbo Power (PL2)': 'NA',
        'Tau': 'NA',
        'IccMAX': 'NA',
        'Memory Make': 'NA',
        'Memory Model': 'NA',
        'Number of DIMMs': 'NA',
        'Memory speed (MT/s)': 'NA',
        'Memory Timings' : 'NA',
        'Motherboard Make': 'NA',
        'Motherboard Model': 'NA',
        'Power supply make': 'NA',
        'Power supply model': 'NA',
        'Power rating': 'NA',
        'BIOS version': 'NA',
        'MCU version': 'NA',
        'Graphics Card Make':'NA',
        'Graphics Card Model': 'NA',
        'TGP': 'NA',
        'Cooler': 'NA',
        'SSD Make': 'NA',
        'SSD Model': 'NA'
    }
    review_chunks = get_sub_prompts(full_review_text)
    for review_chunk in review_chunks:
        new_response = get_test_conditions_chatgpt(review_chunk)

        for attribute in response:
            if attribute in new_response:
                good_response = check_response_quality(attribute,new_response[attribute])
                if response[attribute] == 'NA' and good_response:
                        response[attribute] = new_response[attribute]
                elif response[attribute] != 'NA' and good_response:
                    if new_response[attribute] != response[attribute]:
                        words1 = set(response[attribute].split())
                        words2 = set(new_response[attribute].split())
                        for word in words2:
                            if word not in words1:
                                response[attribute] += ' or ' + word

        print(f"response is:{response}")
        time.sleep(60) # to comply with GPT4 limits
    return response

if __name__=="__main__":
    url = 'https://www.anandtech.com/show/21084/intel-core-i9-14900k-core-i7-14700k-and-core-i5-14600k-review-raptor-lake-refreshed/10'
    full_review_text = get_full_review_text(url,80,90)
    #file_path = '/Users/gkartik/Downloads/aibot/test_audio/GM-G4UDIwqU.txt'
    #full_review_text = ''
    #with open(file_path, 'r') as file:
        #full_review_text = file.read()
    response = collate_multiple_prompt_responses(full_review_text)
    print(response)