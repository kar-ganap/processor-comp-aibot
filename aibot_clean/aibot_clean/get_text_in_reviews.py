import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
from bs4.element import Comment
from .get_related_URLs import get_review_BFS
from .get_responses_test_conditions import get_test_conditions_chatgpt

def tag_visible(element):
    if element.parent.name in ['style', 'script', 'head', 'title', 'meta', '[document]']:
        return False
    if isinstance(element, Comment):
        return False
    return True

def get_full_review_text(url, overall_similarity_threshold=80, initial_similarity_threshold=90):

    options = webdriver.ChromeOptions()
    options.add_argument('--headless')  # Optional for headless mode
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    review_urls = get_review_BFS(url,overall_similarity_threshold,initial_similarity_threshold)
    full_review_text = ''
    for review_url in review_urls:
        driver.get(review_url)
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'footer')))
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            page_text = soup.find_all(text=True)
            visible_text = filter(tag_visible, page_text)
            visible_string = " ".join(t.strip() for t in visible_text)
            full_review_text = full_review_text + visible_string
        except TimeoutException:
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            page_text = soup.find_all(text=True)
            visible_text = filter(tag_visible, page_text)
            visible_string = " ".join(t.strip() for t in visible_text)
            full_review_text = full_review_text + visible_string

    driver.quit()
    return full_review_text

if __name__=="__main__":
    url = 'https://www.anandtech.com/show/21084/intel-core-i9-14900k-core-i7-14700k-and-core-i5-14600k-review-raptor-lake-refreshed'
    prompt = get_full_review_text(url,80,90)
    #print(f"The length of the prompt is:{len(prompt)}")
    print(get_test_conditions_chatgpt(prompt[:len(prompt)//10]))