import os
import json
import boto3
from boto3.dynamodb.conditions import Attr
from decimal import Decimal
from time import sleep

from shared.dynamo_db import get_dynamodb_resource
from shared.date_helpers import get_date_now
from shared.tmdb import get_tmdb_info

def handler(event, context):
    tmdb_api = os.environ.get('TMDB_API')
    tmdb_api_key = os.environ.get('TMDB_API_KEY') 

    response = ''
    info_saved = []

    dynamodb = get_dynamodb_resource()

    table = dynamodb.Table(os.environ.get('TABLE_NAME'))

    if("source" in event and event["source"] == "aws.events"):
        db_response = table.scan(
            FilterExpression=Attr('tempDataToShow').eq(False)
            )

        if 'Items' in db_response:
            items = db_response['Items']
            for item in items:
                tmdb_response = get_tmdb_info(item['objectID'])
        
                if tmdb_response.status_code == 200:
                    
                    response_json = tmdb_response.json()

                    migrate = json.dumps(response_json)

                    parsed_json = json.loads(migrate, parse_float=Decimal)

                    item_to_save = {**item, **parsed_json, "updatedAt": get_date_now()}

                    saved_response = table.put_item(Item=item_to_save)
                    
                    info_saved.append({ 'objectID': item_to_save['objectID'], 'original_name': item_to_save['original_name'] })
                else: 
                    response = "There was an error"

                sleep(3)

            response = {
                "message": info_saved,
                "item_saved": len(info_saved)
                }
        else: 
            response = "There was an error"

    return response
