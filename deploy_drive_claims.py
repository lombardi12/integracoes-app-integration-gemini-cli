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
import urllib.error
import urllib.request

import google.auth
import google.auth.transport.requests

from env_config import get_env, get_required_env, render_integration_template

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')

creds, _ = google.auth.default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
creds.refresh(google.auth.transport.requests.Request())

headers = {
    'Authorization': f'Bearer {creds.token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

version_dict = render_integration_template('drive_claims_integration.json')

upload_body = {
    'content': json.dumps(version_dict),
    'fileFormat': 'JSON',
}

base_url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{INTEGRATION_NAME}'
)
upload_url = f'{base_url}/versions:upload'

print(f'Uploading new integration draft to: {upload_url}...')
req = urllib.request.Request(
    upload_url,
    data=json.dumps(upload_body).encode('utf-8'),
    headers=headers,
    method='POST',
)

try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        vname = res['integrationVersion']['name']
        vid = vname.split('/')[-1]
        print('Upload successful! Version ID:', vid)

        # Publish version
        pub_url = f'{base_url}/versions/{vid}:publish'
        print(f'Publishing version {vid}...')
        pub_req = urllib.request.Request(
            pub_url,
            data=json.dumps({'configParameters': {}}).encode('utf-8'),
            headers=headers,
            method='POST',
        )
        with urllib.request.urlopen(pub_req):
            print('Publish successful! Active version:', vid)
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
