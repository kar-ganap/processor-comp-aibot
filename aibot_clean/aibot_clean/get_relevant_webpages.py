from .search_webpages import google_search, youtube_search
from .check_robots import check_webpage_permits_crawl
from urllib.parse import urlparse
import re

def extract_domain(url):
    # Parse the URL to get the netloc (domain)
    parsed_url = urlparse(url)
    domain = parsed_url.netloc

    # Remove port number if present (e.g., "example.com:80")
    domain = domain.split(':')[0]

    # Split the domain into parts
    parts = domain.split('.')

    # Remove 'www' if it's the first part
    if parts[0] == 'www':
        parts = parts[1:]

    # Consider the last two parts as the main domain and TLD, except for known second-level TLDs
    second_level_tlds = ['co.uk', 'com.au', 'co.jp']  # Extend this list as needed
    if len(parts) >= 3 and '.'.join(parts[-2:]) in second_level_tlds:
        main_domain = parts[-3]  # Take the third last part for second-level TLDs
    else:
        main_domain = parts[-2]  # Take the second last part for standard TLDs

    return main_domain

def webpage_relevance(url):
    # A webpage is irrelevant if it contains any of the irrelevant words in its
    # url and does not contain all relevant words
    url_lower = url.lower()
    irrelevance_filter = set(['forum', 'comment', 'question',
                              'reddit', 'quora'])
    relevance_filter_1 = set(['intel', 'amd'])
    relevance_filter_2 = set(['core', 'ryzen'])

    for irrelevant_word in irrelevance_filter:
        if irrelevant_word in url_lower:
            return False
    filter1 = True
    for relevant_word in relevance_filter_1:
        if relevant_word not in url_lower:
            filter1 = False
    filter2 = True
    for relevant_word in relevance_filter_2:
        if relevant_word not in url_lower:
            filter2 = False
    likely_comp_review = filter1 or filter2
    preferred_domains = set(['anandtech', 'tomshardware','pcmag', 'digitaltrends', 'notebookcheck',
                         'pcworld', 'computerbase'])

    is_preferred_domain_review = extract_domain(url_lower) in preferred_domains
    return likely_comp_review or is_preferred_domain_review

def video_product_relevance(text_with_video_result):
    relevance_filter_1 = set(['intel', 'amd'])
    relevance_filter_2 = set(['core', 'ryzen'])

    filter1 = True
    for relevant_word in relevance_filter_1:
        if relevant_word not in text_with_video_result.lower():
            filter1 = False

    filter2 = True
    for relevant_word in relevance_filter_2:
        if relevant_word not in text_with_video_result.lower():
            filter2 = False

    return filter1 or filter2

def fetch_review_URLs_web(intel_processors, amd_processors):
    pattern = re.compile(r"watch?")
    keywords = [' competitive analysis', ' review', ' comparison', ' head-to-head']

    web_results = set()

    for intel_processor in intel_processors:
        for amd_processor in amd_processors:
            for keyword in keywords:
                query = 'Intel ' + intel_processor + ' vs. AMD ' + amd_processor + keyword
                #print(f"Search query is: {query}")

                status, response = google_search(query)
                if status == 200:
                    for item in response.get('items', []):
                        print(f"Search result is: {item['link']}")
                        if (check_webpage_permits_crawl(item['link'])
                                and not pattern.search(item['link'])
                                and webpage_relevance(item['link'])):
                            web_results.add((item['title'], item['link']))
    return web_results

def fetch_review_URLs_youtube(intel_processors, amd_processors):
    keywords = [' review', ' comparison']

    youtube_results = set()

    for intel_processor in intel_processors:
        for amd_processor in amd_processors:
            for keyword in keywords:
                query = 'Intel ' + intel_processor + ' vs. AMD ' + amd_processor + keyword
                vid_status, vid_response = youtube_search(query)
                if vid_status == 200:
                    for item in vid_response['items']:
                        title = item['snippet']['title']
                        video_id = item['id']['videoId']
                        video_url = f"https://www.youtube.com/watch?v={video_id}"
                        #print(f"video title:{title}")
                        #summary = video_description_summary(vid_response['items'][0]['snippet']['description'])
                        #print(f"GPT3.5 response to description:{summary}")
                        # if (video_relevance(title)
                        #         or video_relevance(summary)):
                        youtube_results.add((title, video_url))
    return youtube_results

if __name__=="__main__":
    intel_processors = ['Core i9-14900K']
    amd_processors = ['Ryzen 9 7950X']
    web = fetch_review_URLs_web(intel_processors,amd_processors)
    video = fetch_review_URLs_youtube(intel_processors, amd_processors)
    print(web)
    print(video)
