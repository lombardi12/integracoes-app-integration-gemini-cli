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

"""Executa teste funcional do fluxo Salesforce CDC -> BigQuery com evento 100% sintético."""

import json
import urllib.error
import urllib.request

import google.auth
import google.auth.transport.requests
from google.cloud import bigquery

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
CDC_INTEGRATION_NAME = get_env('CDC_INTEGRATION_NAME', 'salesforce_opportunity_to_bigquery')
BQ_DATASET_ID = get_env('BQ_DATASET_ID', 'salesforce_staging')
BQ_TABLE_ID = get_env('BQ_TABLE_ID', 'opportunities')

creds, _ = google.auth.default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
creds.refresh(google.auth.transport.requests.Request())
headers = {
    'Authorization': f'Bearer {creds.token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

# Simulated synthetic Salesforce Opportunity CDC Event (100% synthetic data)
salesforce_mock_payload = {
    'ChangeEventHeader': {
        'commitNumber': 12345678,
        'commitUser': '005000000000001AAA',
        'sequenceNumber': 1,
        'entityName': 'Opportunity',
        'changeType': 'CREATE',
        'changeOrigin': 'com/salesforce/api/soap',
        'transactionKey': '0001-tx-key',
    },
    'Id': '006000000000001AAA',
    'Name': 'Acme Ficticia - Expansao Cloud 2026 (Sintetico)',
    'Amount': 150000.0,
    'StageName': 'Closed Won',
    'CloseDate': '2026-11-30',
}

execute_body = {
    'triggerId': 'api_trigger/salesforce_opportunity_test',
    'inputParameters': {
        'salesforce_payload': {
            'jsonValue': json.dumps(salesforce_mock_payload),
        },
    },
}

exec_url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{CDC_INTEGRATION_NAME}:execute'
)
req = urllib.request.Request(
    exec_url,
    data=json.dumps(execute_body).encode('utf-8'),
    headers=headers,
    method='POST',
)

print(f'Invoking {CDC_INTEGRATION_NAME}:execute...')
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        print('Execution ID:', res.get('executionId'))
        print('Output parameters:', json.dumps(res.get('outputParameters', {}), indent=2))
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)

# Now query BigQuery to verify insertion
print(f'\nChecking BigQuery table {BQ_DATASET_ID}.{BQ_TABLE_ID}...')
bq_client = bigquery.Client(project=PROJECT_ID)
query = (
    'SELECT opportunity_id, opportunity_name, amount, stage_name, '
    'close_date, change_type, ingested_at '
    f'FROM `{PROJECT_ID}.{BQ_DATASET_ID}.{BQ_TABLE_ID}` '
    'ORDER BY ingested_at DESC LIMIT 5'
)
rows = list(bq_client.query(query).result())
print(f'Total rows retrieved: {len(rows)}')
for r in rows:
    print(dict(r))
