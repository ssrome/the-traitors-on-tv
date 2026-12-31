import requests
import os
from algoliasearch.search.client import SearchClientSync
import json
import boto3
from boto3.dynamodb.conditions import Attr
from shared.dynamo_db import get_dynamodb_resource

def handler(event, context):
    response = ''
    object_ids_saved = []
    dynamodb = get_dynamodb_resource()

    table = dynamodb.Table(os.environ.get('TABLE_NAME'))

    if 'Records' in event:
        dbEvents = event['Records']

        for dbEvent in dbEvents:
            if dbEvent['eventSource'] == 'aws:dynamodb' and dbEvent['eventName'] == 'MODIFY':
                objectID = dbEvent['dynamodb']['Keys']['objectID']['S']

                db_item = table.get_item(
                    Key={
                        'objectID': objectID
                    }
                )

                if('Item' in db_item):
                    item_to_save = {**db_item['Item'], "objectID": objectID }
                    
                    saved_response = save_to_algolia(item_to_save)
                    
                    object_ids_saved.append(saved_response)

        response = {
            'message': object_ids_saved,
            'item_saved': len(object_ids_saved)
            }

    return response


def save_to_algolia(object_to_save):
  app_id = os.environ.get('ALGOLIA_APPLICATION_ID')
  api_key = os.environ.get('ALGOLIA_API_KEY')
  index_name = os.environ.get('ALGOLIA_INDEX')

  client = SearchClientSync(app_id, api_key)
  record = object_to_save

  saved_response = client.save_object(
    index_name=index_name, body=record,
    )

  client.wait_for_task(
    index_name=index_name,
    task_id=saved_response.task_id,
  )

  return saved_response.object_id