import urllib.robotparser
import urllib.request
import urllib.parse

# Function to retrieve the contents of the robots.txt file
def get_robots_txt(url):
    parsed_url = urllib.parse.urlparse(url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    try:
        with urllib.request.urlopen(robots_url) as response:
            if response.status == 200:
                try:
                    response.read().decode('utf-8')
                except UnicodeDecodeError as e:
                    return f"Content might be binary or not utf-8 encoded. Error: {e}"
                return robots_url
    except Exception as e:
        return f"Error retrieving robots.txt file: {e}"

def check_webpage_permits_crawl(url):

    robots_txt_url = get_robots_txt(url)
    if robots_txt_url.startswith("Error retrieving"):
        return True

    if robots_txt_url.startswith("Content might be binary"):
        return False

    # Initialize the parser
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_txt_url)
    rp.read()

    # Define your crawler's user agent
    user_agent = 'ToyCrawlerForAnalysis'

    # Check if you're allowed to scrape the URL
    is_allowed = rp.can_fetch(user_agent, url)

    return is_allowed