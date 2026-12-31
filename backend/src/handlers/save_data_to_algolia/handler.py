import os
from shared.dynamo_db import get_dynamodb_resource
from shared.algolia import save_to_algolia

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
        print({ "ids_saved": object_ids_saved })
        response = {
            'message': object_ids_saved,
            'item_saved': len(object_ids_saved)
            }

    return response
