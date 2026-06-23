"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v2.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub
4. Adiciona metadados (tags, descrição, técnicas utilizadas)

SIMPLIFICADO: Código mais limpo e direto ao ponto.
"""

import os
import sys
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import ChatPromptTemplate
from utils import load_yaml, check_env_vars, print_section_header

load_dotenv()


PROMPT_FILE = "prompts/bug_to_user_story_v2.yml"
PROMPT_KEY = "bug_to_user_story_v2"


def _unwrap_prompt_data(raw_data: dict) -> dict:
    if PROMPT_KEY in raw_data:
        return raw_data[PROMPT_KEY]

    if len(raw_data) == 1:
        only_value = next(iter(raw_data.values()))
        if isinstance(only_value, dict):
            return only_value

    return raw_data


def _build_chat_prompt(prompt_data: dict) -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", prompt_data["system_prompt"]),
            ("human", prompt_data["user_prompt"]),
        ]
    )


def _build_readme(prompt_data: dict) -> str:
    techniques = ", ".join(prompt_data.get("techniques_applied", []))
    tags = ", ".join(prompt_data.get("tags", []))

    return f"""# bug_to_user_story_v2

{prompt_data.get("description", "Prompt otimizado para converter bugs em User Stories.")}

## Técnicas aplicadas
{techniques}

## Tags
{tags}

## Entrada esperada
Campo `bug_report` contendo o relato do bug.

## Saída esperada
Markdown com User Story no formato `Como um... eu quero... para que...`, critérios de aceitação e contexto técnico quando aplicável.
"""


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """
    Faz push do prompt otimizado para o LangSmith Hub (PÚBLICO).

    Args:
        prompt_name: Nome do prompt
        prompt_data: Dados do prompt

    Returns:
        True se sucesso, False caso contrário
    """
    try:
        chat_prompt = _build_chat_prompt(prompt_data)
        description = prompt_data.get("description", "Prompt otimizado para Bug to User Story")
        tags = list(dict.fromkeys(prompt_data.get("tags", []) + prompt_data.get("techniques_applied", [])))

        url = hub.push(
            prompt_name,
            chat_prompt,
            api_key=os.getenv("LANGSMITH_API_KEY"),
            new_repo_is_public=True,
            new_repo_description=description,
            readme=_build_readme(prompt_data),
            tags=tags,
        )

        print(f"Prompt publicado com sucesso: {prompt_name}")
        print(f"URL: {url}")
        return True

    except Exception as exc:
        print(f"Erro ao publicar prompt '{prompt_name}': {exc}")
        return False


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """
    Valida estrutura básica de um prompt (versão simplificada).

    Args:
        prompt_data: Dados do prompt

    Returns:
        (is_valid, errors) - Tupla com status e lista de erros
    """
    errors = []

    required_fields = ["description", "system_prompt", "user_prompt", "version", "techniques_applied"]
    for field in required_fields:
        if field not in prompt_data:
            errors.append(f"Campo obrigatório faltando: {field}")

    system_prompt = str(prompt_data.get("system_prompt", "")).strip()
    user_prompt = str(prompt_data.get("user_prompt", "")).strip()
    all_text = f"{system_prompt}\n{user_prompt}"

    if not system_prompt:
        errors.append("system_prompt está vazio")

    if not user_prompt:
        errors.append("user_prompt está vazio")

    if "{bug_report}" not in user_prompt:
        errors.append("user_prompt deve conter a variável {bug_report}")

    if "TODO" in all_text or "[TODO]" in all_text:
        errors.append("prompt ainda contém TODO")

    techniques = prompt_data.get("techniques_applied", [])
    if not isinstance(techniques, list) or len(techniques) < 2:
        errors.append("techniques_applied deve listar pelo menos 2 técnicas")

    if "exemplo" not in all_text.lower() or "entrada" not in all_text.lower() or "saída" not in all_text.lower():
        errors.append("prompt deve conter exemplos Few-shot com entrada e saída")

    if "como um" not in all_text.lower() or "eu quero" not in all_text.lower() or "para que" not in all_text.lower():
        errors.append("prompt deve exigir o formato padrão de User Story")

    return len(errors) == 0, errors


def main():
    """Função principal"""
    print_section_header("PUSH DO PROMPT OTIMIZADO")

    if not check_env_vars(["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]):
        return 1

    raw_data = load_yaml(PROMPT_FILE)
    if not raw_data:
        return 1

    prompt_data = _unwrap_prompt_data(raw_data)
    is_valid, errors = validate_prompt(prompt_data)
    if not is_valid:
        print("Prompt inválido:")
        for error in errors:
            print(f"  - {error}")
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")
    prompt_name = f"{username}/bug_to_user_story_v2"

    return 0 if push_prompt_to_langsmith(prompt_name, prompt_data) else 1


if __name__ == "__main__":
    sys.exit(main())
