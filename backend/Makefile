predeploy:
	mkdir dist && cp -r ./src/handlers/. ./dist && cp -r ./src/layers/. ./dist

create-env:
	python3 -m venv env

run-env:
	source env/bin/activate

end-env:
	deactivate

install-be:
	uv pip install -r requirements.txt
	make python-layer

update-req:
	pip freeze > requirements.txt 

uninstall-req:
	pip uninstall -r requirements.txt -y

writeDataToTable:
	aws dynamodb batch-write-item --endpoint-url http://localhost:8000 --request-items file://.config/data/shows.json

start-db:
	docker-compose up -d

stop-db:
	docker-compose down

remove-dependancies-for-tests:
	bash remove-dependancies-for-tests.sh

clean-up-files:
	cd src/layers && bash ./delete-files.sh

copy-shared-files:
	cd src/layers/python_scripts && mkdir shared && cp ../../shared/* ./shared

python-layer: copy-shared-files
	cd src/layers/python_scripts && cp ../../../requirements.txt . && bash ./0-editreqs.sh && ./1-install.sh && ./2-package.sh && cd .. && bash ./delete-files.sh

CallTmdbApi:
	sam local invoke CallTmdbApi --env-vars env.json -e ./events/snsEvent.json

GetIds:
	sam local invoke GetIds --env-vars env.json -e ./events/s3Event.json

GetIdsFromNotion: python-layer
	sam local invoke GetIdsFromNotion --env-vars env.json -e ./events/scheduleEvent.json

GetNotionIdsSavedToDB: python-layer
	sam local invoke GetNotionIdsSavedToDB \
		--docker-network app-network \
		--env-vars env.json \
		-e ./events/scheduleEvent.json

GetTMDBInfoSavedToDB: python-layer
	sam local invoke GetTMDBInfoSavedToDB \
		--docker-network app-network \
		--env-vars env.json \
		-e ./events/scheduleEvent.json

SaveDataToAlgolia: python-layer
	sam local invoke SaveDataToAlgolia \
		--docker-network app-network \
		--env-vars env.json \
		-e ./events/dynamoDBEvent.json

test:
	make delete && pytest

test-watch:
	make delete && pytest-watch