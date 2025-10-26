import requests
import metadata_parser
from urllib.parse import urlparse, parse_qs
from googleapiclient.discovery import build
from .get_responses_test_conditions import video_description_summary
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_domain_name(url):
    # Parse the URL to extract the netloc (network location part)
    parsed_url = urlparse(url)
    hostname = parsed_url.netloc
    # Remove port number if present (e.g., "example.com:80")
    hostname = hostname.split(':')[0]
    # Split the hostname into parts

    parts = hostname.split('.')
    # Focus on the second to last part for the core domain name
    # This accounts for common cases, but might not work perfectly for domains like ".co.uk"
    if len(parts) > 1 and parts[-2] not in ['www', 'm']:
        domain_name = parts[-2].capitalize()
    else:
        domain_name = parts[0].capitalize()  # Default to the first part if there's no clear SLD

    return domain_name

def extract_video_id(youtube_url):
    # Parse the URL to get domain and path
    parsed_url = urlparse(youtube_url)

    if "youtube.com" in parsed_url.netloc:
        # Handle standard and embedded YouTube URLs
        if parsed_url.path == "/watch":
            # Extract 'v' parameter from query string
            video_id = parse_qs(parsed_url.query).get("v", [None])[0]
        elif parsed_url.path.startswith("/embed/"):
            # Directly get the video ID from the path
            video_id = parsed_url.path.split("/")[2]
        else:
            video_id = None
    elif "youtu.be" in parsed_url.netloc:
        # Handle shortened YouTube URLs
        video_id = parsed_url.path.split("/")[1]
    else:
        video_id = None

    return video_id

def fetch_key_metadata(url, type='regular',description_needed=False):
    key_metadata = {}
    description = None

    if type == 'regular':
        page = metadata_parser.MetadataParser(url)
        title = page.get_metadata('title')
        if description_needed:
            description = page.get_metadata('description')
        author = page.get_metadata('author') or 'Unknown author'
        date = page.get_metadata('published_time')
        if not date:
            date = page.get_metadata('date')
        if not date:
            date = page.get_metadata('DC.date.issued')
        website = get_domain_name(url)
        if len(website)<3:
            if page.get_metadatas('og:site_name'):
                website = page.get_metadatas('og:site_name')[0]
    else:
        api_key = os.getenv('YOUTUBE_API_KEY')
        if not api_key:
            raise ValueError("YOUTUBE_API_KEY environment variable is not set")
        youtube = build('youtube', 'v3', developerKey=api_key)
        video_id = extract_video_id(url)
        video_response = youtube.videos().list(part='snippet',id=video_id).execute()
        title = video_response['items'][0]['snippet']['title']
        author = video_response['items'][0]['snippet']['channelTitle']
        if description_needed:
            description = video_response['items'][0]['snippet']['description']
        date = video_response['items'][0]['snippet']['publishedAt']
        website = video_response['items'][0]['snippet']['channelTitle']

    if description_needed:
        if not description:
            description = ''

    key_metadata['Website'] = website
    key_metadata['Title'] = title
    key_metadata['Link'] = url
    key_metadata['Author'] = author
    key_metadata['Date'] = date
    if description_needed:
        key_metadata['Description'] = description

    return key_metadata

if __name__=="__main__":
    #print(fetch_key_metadata('https://www.anandtech.com/show/21084/intel-core-i9-14900k-core-i7-14700k-and-core-i5-14600k-review-raptor-lake-refreshed'))
    print(fetch_key_metadata('https://www.youtube.com/watch?v=YnyykZ8O1Eo',type='video'))