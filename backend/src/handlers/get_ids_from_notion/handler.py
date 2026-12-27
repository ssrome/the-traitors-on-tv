import json
import boto3
from dotenv import load_dotenv
import os
import requests

load_dotenv()

s3 = boto3.client('s3')

def handler(event, context):
 
    response = ''

    if("source" in event and event["source"] == "aws.events"):
        response = "event"

        notion_response = get_info_from_notion(
            notion_url = os.environ.get('NOTION_URL'),
            notion_database_id = os.environ.get('NOTION_DATABASE_ID'),
            notion_secret_key = os.environ.get('NOTION_SECRET_KEY'),
            environment_filter = os.environ.get('ENVIRONMENT_FILTER')
        )
        if notion_response.status_code == 200:
            response = "event"
            info_to_send = []
            response_json = notion_response.json()
            
            for page in response_json["results"]:
                tmdb_id = page["properties"]["TMDB_Id"]["number"]
                tt_show_type = page["properties"]["Type"]["select"]["name"]
                temp_data_to_show = page["properties"]["Temp_Data"]["checkbox"]

                publish_to_sns(tmdb_id, tt_show_type, temp_data_to_show)
                
                info_to_send.append({
                    "id": tmdb_id,
                    "show_type": tt_show_type,
                    "temp_data_to_show": temp_data_to_show
                })
            
            return json.dumps({
                "message": info_to_send
                })
        else:
            response = "There was an error"
    
    return json.dumps({
        "message": response,
        })

def get_info_from_notion(notion_url, notion_database_id, notion_secret_key, environment_filter):
    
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


def publish_to_sns(id, show_type, temp_data_to_show):
    client = boto3.client('sns')
    response = client.publish(
        TargetArn=os.environ.get('SNS_TOPIC'),
        Message=json.dumps({"default":json.dumps({'objectID': id, 'theTraitorsShowType': show_type, 'tempDataToShow': temp_data_to_show})}),
        MessageStructure='json'
    )
    print(response)