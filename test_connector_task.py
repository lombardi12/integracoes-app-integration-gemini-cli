# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import subprocess
import urllib.error
import urllib.request

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
APPINT_SERVICE_ACCOUNT = get_required_env('APPINT_SERVICE_ACCOUNT')
DRIVE_CONNECTOR_NAME = get_env('DRIVE_CONNECTOR_NAME', 'drive-claims-conn')
DRIVE_FOLDER_ID = get_required_env('DRIVE_FOLDER_ID')

token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
headers = {
    'Authorization': f'Bearer {token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

test_int = {
    'description': 'Test Connectors Task for Google Drive',
    'runAsServiceAccount': APPINT_SERVICE_ACCOUNT,
    'triggerConfigs': [
        {
            'label': 'Test Trigger',
            'triggerType': 'API',
            'triggerNumber': '1',
            'triggerId': 'api_trigger/test_drive_conn',
            'properties': {
                'Trigger name': 'test_drive_conn',
            },
            'startTasks': [{'taskId': '1'}],
            'outputVariables': {'names': ['`Task_1_connectorOutputPayload`']},
        },
    ],
    'taskConfigs': [
        {
            'task': 'GenericConnectorTask',
            'taskId': '1',
            'displayName': 'List Drive Files via Connector',
            'parameters': {
                'connectionName': {
                    'key': 'connectionName',
                    'value': {
                        'stringValue': (
                            f'projects/{PROJECT_ID}/locations/{LOCATION}'
                            f'/connections/{DRIVE_CONNECTOR_NAME}'
                        ),
                    },
                },
                'operation': {'key': 'operation', 'value': {'stringValue': 'LIST_ENTITIES'}},
                'entityType': {'key': 'entityType', 'value': {'stringValue': 'Files'}},
                'filterClause': {
                    'key': 'filterClause',
                    'value': {
                        'stringValue': f"'{DRIVE_FOLDER_ID}' in parents and trashed = false",
                    },
                },
                'connectorOutputPayload': {
                    'key': 'connectorOutputPayload',
                    'value': {'stringValue': '$`Task_1_connectorOutputPayload`$'},
                },
            },
        },
    ],
    'integrationParameters': [
        {
            'key': '`Task_1_connectorOutputPayload`',
            'dataType': 'STRING_VALUE',
            'inputOutputType': 'OUT',
        },
    ],
}

base_url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{INTEGRATION_NAME}'
)
url = f'{base_url}/versions:upload'
req = urllib.request.Request(
    url,
    data=json.dumps({'content': json.dumps(test_int), 'fileFormat': 'JSON'}).encode(),
    headers=headers,
    method='POST',
)
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode())
        vid = res['integrationVersion']['name'].split('/')[-1]
        print('Uploaded test draft version:', vid)

        # Publish
        pub_url = f'{base_url}/versions/{vid}:publish'
        pub_req = urllib.request.Request(
            pub_url,
            data=json.dumps({'configParameters': {}}).encode('utf-8'),
            headers=headers,
            method='POST',
        )
        with urllib.request.urlopen(pub_req):
            print('Published test version!')

        # Execute test
        exec_url = f'{base_url}:execute'
        exec_payload = {'triggerId': 'api_trigger/test_drive_conn'}
        exec_req = urllib.request.Request(
            exec_url,
            data=json.dumps(exec_payload).encode('utf-8'),
            headers=headers,
            method='POST',
        )
        with urllib.request.urlopen(exec_req) as exec_resp:
            exec_res = json.loads(exec_resp.read().decode('utf-8'))
            print('Execution ID:', exec_res.get('executionId'))
            print('Output Parameters:')
            print(json.dumps(exec_res.get('outputParameters', {}), indent=2))
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.read().decode())
