import requests
import os

def get_tmdb_info(series_id):
    tmdb_api = os.environ.get('TMDB_API')
    tmdb_api_key = os.environ.get('TMDB_API_KEY') 
    url = tmdb_api + str(series_id)
        
    params = {
        "api_key": tmdb_api_key
    }

    headers = {
        "accept": "application/json",
    }

    return requests.get(url, params=params, headers=headers)