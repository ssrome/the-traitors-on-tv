import json
import boto3
from dotenv import load_dotenv
import os
from shared.dynamo_db import get_dynamodb_resource
from shared.notion import get_info_from_notion
from shared.date_helpers import get_date_now

load_dotenv()

def handler(event, context):
 
    response = ''  

    dynamodb = get_dynamodb_resource()

    table = dynamodb.Table(os.environ.get('TABLE_NAME'))

    if("source" in event and event["source"] == "aws.events"):

        notion_response = get_info_from_notion()

        if notion_response.status_code == 200:
            info_to_save = []
            response_json = notion_response.json()

            for page in response_json["results"]:
                tmdb_id = str(page["properties"]["TMDB_Id"]["number"])
                tt_show_type = page["properties"]["Type"]["select"]["name"]
                temp_data_to_show = page["properties"]["Temp_Data"]["checkbox"]

                item_to_save = {
                        "objectID": tmdb_id,
                        "showType": tt_show_type,
                        "tempDataToShow": temp_data_to_show,
                        "savedToAlgolia": False,
                        "createdAt": get_date_now()
                    }

                db_item = table.get_item(
                    Key={
                        'objectID': tmdb_id
                    }
                )

                if('Item' not in db_item):
                    saved_response = table.put_item(Item=item_to_save)
                    
                    info_to_save.append(item_to_save)
            
            response = info_to_save
        else:
            response = "There was an error"
    
    return json.dumps({
        "message": response,
        })
