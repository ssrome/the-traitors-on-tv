import requests
from dotenv import load_dotenv
import os

def get_info_from_notion():
    notion_url = os.environ.get('NOTION_URL')
    notion_database_id = os.environ.get('NOTION_DATABASE_ID')
    notion_secret_key = os.environ.get('NOTION_SECRET_KEY')
    environment_filter = os.environ.get('ENVIRONMENT_FILTER')
    
    headers = {
        "Authorization": "Bearer " + notion_secret_key,
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28",
    }

    filter = {
        "filter": {
            "property": "Env",
            "multi_select": {
                "contains": environment_filter
            }
        }
    }

    try:

        url = notion_url + notion_database_id + '/query'
    
        response = requests.post(url, json=filter, headers=headers)
        return response
    
    except Exception as e:
        print(e)
        print('Error getting information')
        raise e
