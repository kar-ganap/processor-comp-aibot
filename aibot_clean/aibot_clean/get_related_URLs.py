import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from fuzzywuzzy import fuzz

def initial_similarity_score(url1, url2):
    # Calculate the length up to which the comparison is most relevant
    # For example, compare up to the first query parameter or hash
    comparison_length = max(min(url1.find('?'), url1.find('#'), len(url1)), min(int(0.75*len(url1)),int(0.75*len(url2))))
    # Extract the base parts of the URLs
    base_url1 = url1[:comparison_length]
    base_url2 = url2[:comparison_length]
    # Compute the similarity score using only the base parts
    score = fuzz.ratio(base_url1, base_url2)
    return score

def extract_all_URLs(original_url):
    # Fetch the content of the webpage
    response = requests.get(original_url)
    # Use BeautifulSoup to parse the HTML content
    soup = BeautifulSoup(response.text, 'html.parser')
    # Find all hyperlinks in the webpage
    links = soup.find_all('a')
    # Extract the URLs from the href attribute of each <a> tag
    urls = [link.get('href') for link in links if link.get('href') is not None]
    # Convert relative URLs to absolute URLs
    absolute_urls = set([urljoin(response.url, url) for url in urls if urljoin(response.url, url) != original_url])
    # for i, absolute_url in enumerate(absolute_urls):
    #     print(f"Abs URL {i+1}:{absolute_url}")
    return absolute_urls

def extract_other_pages(original_url, overall_similarity_threshold=80, initial_similarity_threshold=90):
    related_urls = extract_all_URLs(original_url)
    similarity_scores = [(related_url, fuzz.ratio(original_url, related_url), initial_similarity_score(original_url,related_url)) for related_url in related_urls]
    similar_urls = [url for url, score, init_score in similarity_scores if score > overall_similarity_threshold and init_score> initial_similarity_threshold]
    similar_urls = [url for url in similar_urls if 'comment' not in url]
    # for i, similar_url in enumerate(similar_urls):
    #     print(f"Similar URL {i+1}:{similar_url}")
    return similar_urls

def get_review_BFS(start_url, overall_similarity_threshold=80, initial_similarity_threshold=90):
    queue = [start_url]
    visit_order = [start_url]  # List to keep track of the visitation order

    while queue:
        current_node = queue.pop(0)
        for neighbor in extract_other_pages(current_node,overall_similarity_threshold,initial_similarity_threshold):
            if neighbor not in visit_order:
                queue.append(neighbor)
                visit_order.append(neighbor)

    return visit_order

if __name__=="__main__":
    url = 'https://www.anandtech.com/show/21084/intel-core-i9-14900k-core-i7-14700k-and-core-i5-14600k-review-raptor-lake-refreshed'
    visit_order = get_review_BFS(url)
    print(f"length:{len(visit_order)}")