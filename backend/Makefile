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

createtable:
	aws dynamodb create-table --cli-input-json file://.config/tables/shows.json --endpoint-url http://localhost:8000

writeDataToTable:
	aws dynamodb batch-write-item --endpoint-url http://localhost:8000 --request-items file://.config/data/shows.json

setupTables: start-db
	make createtable 
	make writeDataToTable

start-db:
	docker-compose up -d

stop-db:
	docker-compose down

remove-dependancies-for-tests:
	bash remove-dependancies-for-tests.sh

python-layer:
	cd src/layers/python_scripts && cp ../../../requirements.txt . && bash ./0-editreqs.sh && ./1-install.sh && ./2-package.sh

CallTmdbApi:
	make python-layer && sam local invoke CallTmdbApi --env-vars env.json -e ./events/snsEvent.json

GetIds:
	make python-layer && sam local invoke GetIds --env-vars env.json -e ./events/s3Event.json

GetIdsFromNotion: 
	make python-layer && sam local invoke GetIdsFromNotion --env-vars env.json -e ./events/scheduleEvent.json

delete:
	cd src/layers && bash ./delete-files.sh

test:
	make delete && pytest

test-watch:
	make delete && pytest-watch