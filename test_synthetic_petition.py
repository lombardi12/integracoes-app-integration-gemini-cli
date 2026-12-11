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

"""Teste funcional com petição jurídica 100% SINTÉTICA (dados fictícios para demonstração)."""

import json
import subprocess
import urllib.request

from env_config import get_env, get_required_env

PROJECT_ID = get_required_env('GCP_PROJECT_ID')
LOCATION = get_env('GCP_LOCATION', 'us-central1')
INTEGRATION_NAME = get_env('INTEGRATION_NAME', 'drive_claims_to_sheets')
TRIGGER_NAME = get_env('TRIGGER_NAME', 'drive_claims_processor')

token = subprocess.check_output(['gcloud', 'auth', 'print-access-token']).decode().strip()
headers = {
    'Authorization': f'Bearer {token}',
    'User-Agent': 'agent-skills/1.0 (skill:application-integration-authoring)',
    'Content-Type': 'application/json',
}

# AVISO: Todos os nomes, documentos, endereços e números abaixo são 100% SINTÉTICOS
# e fictícios, criados exclusivamente para validação técnica do fluxo de demonstração.
synthetic_petition_text = """[DOCUMENTO 100% SINTÉTICO PARA DEMONSTRAÇÃO]
PETIÇÃO INICIAL (EXEMPLO FICTÍCIO)
Autos do Processo Sintético nº 0000000-00.2026.0.00.0000
EXCELENTÍSSIMO(A) SENHOR(A) DOUTOR(A) JUIZ(A) DE DIREITO DA 2ª VARA CÍVEL FICTÍCIA DA COMARCA DE SÃO PAULO - SP

I. QUALIFICAÇÃO DAS PARTES (DADOS FICTÍCIOS)
PESSOA FICTÍCIA EXEMPLO, nacionalidade brasileira, analista de sistemas fictício, RG nº 00.000.000-0 SSP/SP, CPF nº 000.000.000-00, residente na Rua Exemplo Sintético, 100, São Paulo/SP, vem propor a presente:
AÇÃO DE COBRANÇA C/C INDENIZAÇÃO POR PERDAS E DANOS (SIMULAÇÃO)
em face de EMPRESA FICTÍCIA VAREJO DIGITAL LTDA., CNPJ nº 00.000.000/0001-00, com sede na Av. Exemplo Fictício, 1000, São Paulo/SP, pelos fatos sintéticos a seguir expostos.

II. DOS FATOS E DO INADIMPLEMENTO (CENÁRIO SINTÉTICO)
A parte autora fictícia firmou com a parte ré fictícia Contrato de Serviços de Nuvem de demonstração em 15/05/2026. Todos os serviços simulados foram homologados em 20/10/2026.
Resta pendente a parcela sintética de R$ 3.250,00, vencida em 01/11/2026. As despesas operacionais simuladas decorrentes do inadimplemento somam R$ 1.500,00.

III. DOS PEDIDOS E REQUERIMENTOS
Diante do exposto (cenário de teste sintético), requer:
A citação da Ré fictícia para responder à presente ação;
A procedência para condenar a Ré ao pagamento principal de R$ 3.250,00;
A condenação da Ré a indenização por perdas e danos de R$ 1.500,00;
A condenação da Ré em custas processuais e honorários advocatícios.

IV. DO VALOR DA CAUSA
Dá-se à causa sintética o valor de R$ 4.750,00 (quatro mil e setecentos e cinquenta reais).

V. ENCERRAMENTO E DATA
Termos em que, pede e espera deferimento.
São Paulo/SP, 14 de novembro de 2026.
Advogado Fictício Exemplo - OAB/SP 000.000"""

test_payload = {
    'triggerId': f'api_trigger/{TRIGGER_NAME}',
    'inputParameters': {
        'document_name': {
            'stringValue': 'Peticao_Inicial_Sintetica_Exemplo.gdoc',
        },
        'document_content': {
            'stringValue': synthetic_petition_text,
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

print(f'Executando {INTEGRATION_NAME} com payload 100% sintético...')
with urllib.request.urlopen(req) as resp:
    res = json.loads(resp.read().decode('utf-8'))
    print('Execution ID:', res.get('executionId'))
    print('\nOutput Parameters:')
    print(json.dumps(res.get('outputParameters', {}), indent=2, ensure_ascii=False))
