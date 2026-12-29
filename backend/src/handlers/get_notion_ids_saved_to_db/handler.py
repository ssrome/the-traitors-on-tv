import json
import boto3
from dotenv import load_dotenv
import os
import requests
from botocore.config import Config

load_dotenv()

def handler(event, context):
 
    response = ''  

    table = get_dynamodb_resource().Table(os.environ.get('TABLE_NAME'))

    if("source" in event and event["source"] == "aws.events"):

        notion_response = get_info_from_notion(
            notion_url = os.environ.get('NOTION_URL'),
            notion_database_id = os.environ.get('NOTION_DATABASE_ID'),
            notion_secret_key = os.environ.get('NOTION_SECRET_KEY'),
            environment_filter = os.environ.get('ENVIRONMENT_FILTER')
        )

        if notion_response.status_code == 200:
            info_to_save = []
            response_json = notion_response.json()

            
            for page in response_json["results"]:
                tmdb_id = page["properties"]["TMDB_Id"]["number"]
                tt_show_type = page["properties"]["Type"]["select"]["name"]
                temp_data_to_show = page["properties"]["Temp_Data"]["checkbox"]

                item_to_save = {
                        "id": tmdb_id,
                        "show_type": tt_show_type,
                        "temp_data_to_show": temp_data_to_show,
                        "saved_to_algolia": False
                    }

                db_item = table.get_item(
                    Key={
                        'id': tmdb_id
                    }
                )

                if('Item' not in db_item):
                    saved_response = table.put_item(Item=item_to_save)
                    
                    info_to_save.append(item_to_save)
            
            return json.dumps({
                "message": info_to_save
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

def get_dynamodb_resource():
    endpoint_url=os.getenv("DYNAMODB_ENDPOINT_URL"),
    region=os.getenv("AWS_REGION", "eu-west-1")

    if endpoint_url:
        return boto3.resource(
            'dynamodb',
            endpoint_url=endpoint_url,
            region_name=region,
            aws_access_key_id="dummy",
            aws_secret_access_key="dummy",
            aws_session_token=None,
            )
    return boto3.resource('dynamodb', region_name=region)