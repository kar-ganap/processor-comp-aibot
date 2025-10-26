import requests

def google_search(query, **kwargs):

    api_key = 'AIzaSyCrGOhRn4N8J7Re3lSgbmWqAO8LSPg6J9s'
    cse_id = '204a74954fae64245'

    params = {
            'q': query,
            'key': api_key,
            'cx': cse_id,
        }
    search_url = "https://www.googleapis.com/customsearch/v1"
    params.update(kwargs)
    response = requests.get(search_url, params=params)
    return response.status_code, response.json()

def youtube_search(query, **kwargs):

    api_key = 'AIzaSyBSj00uJakT5J9XlitjKeIXcayDSfP4ZgQ'
    params = {
            'part': 'snippet',
            'q': query,
            'type': 'video',
            'maxResults': 10,
            'key': api_key,
            'relevanceLanguage': 'en',
    }
    search_url = "https://www.googleapis.com/youtube/v3/search"
    params.update(kwargs)
    response = requests.get(search_url, params=params)

    return response.status_code, response.json()

if __name__=="__main__":
    query = "Intel vs. AMD rivalry"
    status,response = youtube_search(query)
    #print(status)
    print(response)