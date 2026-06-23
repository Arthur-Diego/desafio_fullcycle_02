"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml

SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()


SOURCE_PROMPT = "leonanluppi/bug_to_user_story_v1"
OUTPUT_FILE = Path("prompts/bug_to_user_story_v1.yml")


def _extract_template(message) -> str:
    """Extrai o texto de um message template do LangChain."""
    prompt = getattr(message, "prompt", None)
    if prompt is not None and hasattr(prompt, "template"):
        return prompt.template

    if hasattr(message, "template"):
        return message.template

    if hasattr(message, "content"):
        return message.content

    return str(message)


def _prompt_to_yaml(prompt) -> dict:
    system_prompt = ""
    user_prompt = ""

    for message in getattr(prompt, "messages", []):
        class_name = message.__class__.__name__.lower()
        template = _extract_template(message)

        if "system" in class_name:
            system_prompt = template
        elif "human" in class_name or "user" in class_name:
            user_prompt = template

    if not system_prompt and hasattr(prompt, "template"):
        system_prompt = prompt.template

    if not user_prompt:
        user_prompt = "{bug_report}"

    return {
        "bug_to_user_story_v1": {
            "description": "Prompt inicial de baixa qualidade para converter relatos de bugs em User Stories",
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "version": "v1",
            "source": SOURCE_PROMPT,
            "input_variables": list(getattr(prompt, "input_variables", ["bug_report"])),
            "tags": ["bug-analysis", "user-story", "product-management"],
        }
    }


def pull_prompts_from_langsmith():
    print_section_header("PULL DO PROMPT INICIAL")

    if not check_env_vars(["LANGSMITH_API_KEY"]):
        return False

    try:
        print(f"Puxando prompt do LangSmith Hub: {SOURCE_PROMPT}")
        prompt = hub.pull(SOURCE_PROMPT, api_key=os.getenv("LANGSMITH_API_KEY"))

        prompt_data = _prompt_to_yaml(prompt)
        if not save_yaml(prompt_data, str(OUTPUT_FILE)):
            return False

        print(f"Prompt salvo em: {OUTPUT_FILE}")
        return True

    except Exception as exc:
        print(f"Erro ao fazer pull do prompt '{SOURCE_PROMPT}': {exc}")
        return False


def main():
    """Função principal"""
    return 0 if pull_prompts_from_langsmith() else 1


if __name__ == "__main__":
    sys.exit(main())
