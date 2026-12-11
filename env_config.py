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

"""Utilitários de carregamento de variáveis de ambiente (.env) e templates."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

_ENV_LOADED = False


def load_dotenv(env_path: Optional[Path] = None) -> None:
    """Carrega pares KEY=VALUE de um arquivo .env local sem sobrescrever os.environ."""
    global _ENV_LOADED
    if _ENV_LOADED and env_path is None:
        return

    candidate = env_path or (Path(__file__).resolve().parent / ".env")
    if candidate.is_file():
        for raw_line in candidate.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            if key:
                os.environ.setdefault(key, value)

    if env_path is None:
        _ENV_LOADED = True


def get_required_env(name: str) -> str:
    """Retorna uma variável de ambiente obrigatória ou lança erro orientativo."""
    load_dotenv()
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Variável de ambiente obrigatória '{name}' não definida. "
            "Copie '.env.sample' para '.env' e preencha os valores do seu ambiente "
            "ou exporte a variável no shell."
        )
    return value


def get_env(name: str, default: str) -> str:
    """Retorna uma variável de ambiente opcional com fallback padrão."""
    load_dotenv()
    value = os.environ.get(name, "").strip()
    return value or default


def get_vertex_agent_endpoint_url() -> str:
    """Retorna a URL do agente na Vertex AI via env direta ou parâmetros compostos."""
    load_dotenv()
    direct_url = os.environ.get("VERTEX_AI_AGENT_ENDPOINT_URL", "").strip()
    if direct_url:
        return direct_url

    location = get_env("VERTEX_AI_LOCATION", "us-west1")
    project_number = get_required_env("GCP_PROJECT_NUMBER")
    engine_id = get_required_env("VERTEX_AI_REASONING_ENGINE_ID")
    return (
        f"https://{location}-aiplatform.googleapis.com/v1beta1/"
        f"projects/{project_number}/locations/{location}/"
        f"reasoningEngines/{engine_id}/a2a/v1/message:stream"
    )


def render_integration_template(
    template_path: str = "drive_claims_integration.json",
    overrides: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Carrega o JSON template da integração e substitui placeholders em memória."""
    load_dotenv()
    raw_text = Path(template_path).read_text(encoding="utf-8")

    replacements = {
        "${APPINT_SERVICE_ACCOUNT}": get_required_env("APPINT_SERVICE_ACCOUNT"),
        "${AUTH_CONFIG_ID}": get_required_env("AUTH_CONFIG_ID"),
        "${DRIVE_FOLDER_ID}": get_required_env("DRIVE_FOLDER_ID"),
        "${DRIVE_PROCESSED_FOLDER_ID}": get_required_env("DRIVE_PROCESSED_FOLDER_ID"),
        "${SHEETS_SPREADSHEET_ID}": get_required_env("SHEETS_SPREADSHEET_ID"),
        "${SHEETS_SHEET_NAME}": get_env("SHEETS_SHEET_NAME", "Sheet1"),
        "${VERTEX_AI_AGENT_ENDPOINT_URL}": get_vertex_agent_endpoint_url(),
    }
    if overrides:
        replacements.update(overrides)

    rendered = raw_text
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)

    return json.loads(rendered)
