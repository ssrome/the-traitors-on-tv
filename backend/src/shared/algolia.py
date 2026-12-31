import os
from algoliasearch.search.client import SearchClientSync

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