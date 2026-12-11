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

"""Depura snapshots de execução de uma integração (use CLI arg ou EXECUTION_ID no .env)."""

import json
import subprocess
import sys
import urllib.request

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
EXECUTION_ID = sys.argv[1] if len(sys.argv) > 1 else get_required_env('EXECUTION_ID')

token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
headers = {'Authorization': f'Bearer {token}'}
url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{INTEGRATION_NAME}/executions/{EXECUTION_ID}'
)
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())

snap4 = data['eventExecutionDetails']['eventExecutionSnapshot'][4]
params_list = snap4['eventParams']['parameters']
param_map = {p['key']: p.get('value', {}) for p in params_list}

body = param_map['`Task_5_responseBody`']['stringValue']
print('Task 5 Body length:', len(body))

# Extraction algorithm in pure JS style
result = None
lines = body.split('\n')
for line in reversed(lines):
    line = line.strip()
    if line.startswith('data:'):
        json_str = line[5:].strip()
        try:
            d = json.loads(json_str)
            if 'artifactUpdate' in d:
                text = d['artifactUpdate']['artifact']['parts'][0]['text']
                if 'acima_de_mil' in text:
                    result = json.loads(text)
                    break
            elif 'statusUpdate' in d:
                text = d['statusUpdate']['status']['message']['content'][0]['text']
                if 'acima_de_mil' in text:
                    result = json.loads(text)
                    break
        except Exception:
            pass

print('Extracted result:', json.dumps(result, indent=2, ensure_ascii=False))
