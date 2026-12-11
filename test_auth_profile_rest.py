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

"""Teste de AuthConfig em GenericRestV2Task para Google Sheets com registro 100% sintético."""

import json
import subprocess
import urllib.error
import urllib.request

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
APPINT_SERVICE_ACCOUNT = get_required_env('APPINT_SERVICE_ACCOUNT')
AUTH_CONFIG_ID = get_required_env('AUTH_CONFIG_ID')
SHEETS_SPREADSHEET_ID = get_required_env('SHEETS_SPREADSHEET_ID')
SHEETS_SHEET_NAME = get_env('SHEETS_SHEET_NAME', 'Sheet1')

token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
headers = {
    'Authorization': f'Bearer {token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

sheets_append_url = (
    f'https://sheets.googleapis.com/v4/spreadsheets/{SHEETS_SPREADSHEET_ID}'
    f'/values/{SHEETS_SHEET_NAME}!A1:append?valueInputOption=USER_ENTERED'
)

test_int = {
    'description': 'Test AuthConfig on GenericRestV2Task for Sheets',
    'runAsServiceAccount': APPINT_SERVICE_ACCOUNT,
    'triggerConfigs': [
        {
            'label': 'Test Trigger Sheets REST',
            'triggerType': 'API',
            'triggerNumber': '1',
            'triggerId': 'api_trigger/test_sheets_rest',
            'properties': {'Trigger name': 'test_sheets_rest'},
            'startTasks': [{'taskId': '1'}],
            'outputVariables': {'names': ['`Task_1_responseBody`', '`Task_1_responseStatus`']},
        },
    ],
    'taskConfigs': [
        {
            'task': 'GenericRestV2Task',
            'taskId': '1',
            'displayName': 'Append Claim to Google Sheets',
            'parameters': {
                'throwError': {'key': 'throwError', 'value': {'booleanValue': False}},
                'responseBody': {'key': 'responseBody', 'value': {'stringArray': {'stringValues': ['$`Task_1_responseBody`$']}}},
                'responseHeader': {'key': 'responseHeader', 'value': {'stringArray': {'stringValues': ['$`Task_1_responseHeader`$']}}},
                'responseStatus': {'key': 'responseStatus', 'value': {'stringArray': {'stringValues': ['$`Task_1_responseStatus`$']}}},
                'userAgent': {'key': 'userAgent', 'value': {'stringValue': ''}},
                'httpMethod': {'key': 'httpMethod', 'value': {'stringValue': 'POST'}},
                'url': {'key': 'url', 'value': {'stringValue': sheets_append_url}},
                'urlFetchingService': {'key': 'urlFetchingService', 'value': {'stringValue': 'HARPOON'}},
                'useSSL': {'key': 'useSSL', 'value': {'booleanValue': False}},
                'disableSSLValidation': {'key': 'disableSSLValidation', 'value': {'booleanValue': False}},
                'followRedirects': {'key': 'followRedirects', 'value': {'booleanValue': True}},
                'requestorId': {'key': 'requestorId', 'value': {'stringValue': ''}},
                'authConfig': {
                    'key': 'authConfig',
                    'value': {
                        'jsonValue': json.dumps({
                            '@type': 'type.googleapis.com/enterprise.crm.eventbus.authconfig.AuthConfigTaskParam',
                            'authConfigId': AUTH_CONFIG_ID,
                        }),
                    },
                },
                'requestBody': {
                    'key': 'requestBody',
                    'value': {
                        'stringValue': json.dumps({
                            'range': f'{SHEETS_SHEET_NAME}!A1',
                            'majorDimension': 'ROWS',
                            'values': [
                                [
                                    '20/11/2026 01:50',
                                    'Peticao_Inicial_Sintetica_001.pdf',
                                    'Petição Inicial (Sintética)',
                                    '0000000-00.2026.0.00.0000',
                                    'Autor Fictício Exemplo',
                                    'Banco Fictício Soluções S/A',
                                    12500,
                                    'Dado 100% sintético - Via AuthConfig REST',
                                ],
                            ],
                        }),
                    },
                },
                'httpParams': {'key': 'httpParams'},
                'urlQueryStrings': {'key': 'urlQueryStrings'},
                'additionalHeaders': {'key': 'additionalHeaders'},
            },
        },
    ],
    'integrationParameters': [
        {'key': '`Task_1_responseBody`', 'dataType': 'STRING_VALUE', 'inputOutputType': 'OUT'},
        {'key': '`Task_1_responseHeader`', 'dataType': 'STRING_VALUE', 'inputOutputType': 'OUT'},
        {'key': '`Task_1_responseStatus`', 'dataType': 'STRING_VALUE', 'inputOutputType': 'OUT'},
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
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode())
    vid = res['integrationVersion']['name'].split('/')[-1]
    print('Uploaded draft:', vid)

pub_url = f'{base_url}/versions/{vid}:publish'
pub_req = urllib.request.Request(
    pub_url,
    data=json.dumps({'configParameters': {}}).encode('utf-8'),
    headers=headers,
    method='POST',
)
with urllib.request.urlopen(pub_req) as pub_resp:
    print('Published status:', pub_resp.status)

exec_url = f'{base_url}:execute'
exec_payload = {'triggerId': 'api_trigger/test_sheets_rest'}
exec_req = urllib.request.Request(
    exec_url,
    data=json.dumps(exec_payload).encode('utf-8'),
    headers=headers,
    method='POST',
)
try:
    with urllib.request.urlopen(exec_req) as exec_resp:
        exec_res = json.loads(exec_resp.read().decode('utf-8'))
        print('Execution ID:', exec_res.get('executionId'))
        print('Output Parameters:')
        print(json.dumps(exec_res.get('outputParameters', {}), indent=2))
except urllib.error.HTTPError as e:
    print('Execute HTTPError:', e.code, e.read().decode())
