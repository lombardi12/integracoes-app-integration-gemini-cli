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
import urllib.request

from env_config import get_env, get_required_env, render_integration_template

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
APPINT_SERVICE_ACCOUNT = get_required_env('APPINT_SERVICE_ACCOUNT')
AUTH_CONFIG_ID = get_required_env('AUTH_CONFIG_ID')

auth_proto_value = json.dumps({
    '@type': 'type.googleapis.com/enterprise.crm.eventbus.authconfig.AuthConfigTaskParam',
    'authConfigId': AUTH_CONFIG_ID,
})

# Render placeholders in memory without overwriting the tracked template JSON
v = render_integration_template('drive_claims_integration.json')

# Update runAsServiceAccount
v['runAsServiceAccount'] = APPINT_SERVICE_ACCOUNT

# Ensure authConfig on tasks 1, 3, 7, and 9
for t in v['taskConfigs']:
    if 'additionalHeaders' in t.get('parameters', {}):
        t['parameters']['additionalHeaders'] = {'key': 'additionalHeaders'}

    if t['taskId'] in ['1', '3', '7', '9']:
        t['parameters']['authConfig'] = {
            'key': 'authConfig',
            'value': {
                'jsonValue': auth_proto_value,
            },
        }

    # Ensure JavaScript tasks define both executeScript and executesScript
    if t.get('task') == 'JavaScriptTask':
        s = t['parameters']['script']['value']['stringValue']
        if 'function executeScript' not in s:
            s += '\nfunction executeScript(event) { return executesScript(event); }\n'
        if 'var executesScript = executeScript;' not in s and 'function executesScript' not in s:
            s += '\nvar executesScript = executeScript;\n'
        t['parameters']['script']['value']['stringValue'] = s

print('Prepared in-memory integration definition from drive_claims_integration.json.')

# Deploy and publish
token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
headers = {
    'Authorization': f'Bearer {token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

upload_body = {
    'content': json.dumps(v),
    'fileFormat': 'JSON',
}

base_url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{INTEGRATION_NAME}'
)
url = f'{base_url}/versions:upload'
req = urllib.request.Request(url, data=json.dumps(upload_body).encode(), headers=headers, method='POST')
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode())
    vid = res['integrationVersion']['name'].split('/')[-1]
    print('Uploaded Version ID:', vid)

pub_url = f'{base_url}/versions/{vid}:publish'
pub_req = urllib.request.Request(
    pub_url,
    data=json.dumps({'configParameters': {}}).encode('utf-8'),
    headers=headers,
    method='POST',
)
with urllib.request.urlopen(pub_req) as pub_resp:
    print('Published status:', pub_resp.status)
