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

"""Teste funcional via API com payload de documento 100% sintético."""

import json
import urllib.error
import urllib.request

import google.auth
import google.auth.transport.requests

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
TRIGGER_NAME = get_env('TRIGGER_NAME', 'drive_claims_processor')

creds, _ = google.auth.default(scopes=['https://www.googleapis.com/auth/cloud-platform'])
creds.refresh(google.auth.transport.requests.Request())

headers = {
    'Authorization': f'Bearer {creds.token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

# Example: Testing with a 100% synthetic sample claim exceeding R$ 1000
test_payload = {
    'triggerId': f'api_trigger/{TRIGGER_NAME}',
    'inputParameters': {
        'document_name': {
            'stringValue': 'Peticao_Inicial_Sintetica_001.pdf',
        },
        'document_content': {
            'stringValue': (
                '[DOCUMENTO 100% SINTÉTICO PARA DEMONSTRAÇÃO]\n'
                'EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO DA 1ª VARA CÍVEL FICTÍCIA.\n\n'
                'AUTOR: Autor Fictício Exemplo, empresário (dado sintético).\n'
                'RÉU: Banco Fictício Soluções S/A.\n'
                'PROCESSO: 0000000-00.2026.0.00.0000\n'
                'DATA: 15/11/2026\n\n'
                'DOS FATOS E DO PEDIDO (CENÁRIO SINTÉTICO):\n'
                'O autor fictício ingressa com simulação de Ação Declaratória c/c Repetição de Indébito '
                'em virtude de descontos simulados em conta corrente.\n\n'
                'DO VALOR DA CAUSA:\n'
                'Dá-se à causa sintética o valor de R$ 12.500,00 (doze mil e quinhentos reais).\n'
                'Nestes termos, pede deferimento.'
            ),
        },
    },
}

exec_url = (
    f'https://integrations.googleapis.com/v1/projects/{PROJECT_ID}'
    f'/locations/{LOCATION}/integrations/{INTEGRATION_NAME}:execute'
)
req = urllib.request.Request(
    exec_url,
    data=json.dumps(test_payload).encode('utf-8'),
    headers=headers,
    method='POST',
)

print(f'Invocando {INTEGRATION_NAME} com payload 100% sintético...')
try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        print('Execution ID:', res.get('executionId'))
        print('\nOutput Parameters:')
        print(json.dumps(res.get('outputParameters', {}), indent=2, ensure_ascii=False))
except urllib.error.HTTPError as e:
    print('HTTPError:', e.code, e.read().decode('utf-8'))
except Exception as e:
    print('Error:', e)
