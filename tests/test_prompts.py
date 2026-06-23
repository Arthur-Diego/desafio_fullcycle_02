"""
Testes automatizados para validação de prompts.
"""
import pytest
import yaml
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

PROMPT_FILE = Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"
PROMPT_KEY = "bug_to_user_story_v2"

def load_prompts(file_path: str):
    """Carrega prompts do arquivo YAML."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    if PROMPT_KEY in data:
        return data[PROMPT_KEY]

    return data


def prompt_text(prompt_data: dict) -> str:
    """Concatena os campos textuais relevantes do prompt."""
    parts = [
        str(prompt_data.get("system_prompt", "")),
        str(prompt_data.get("user_prompt", "")),
        str(prompt_data.get("description", "")),
    ]
    return "\n".join(parts)

class TestPrompts:
    def test_prompt_has_system_prompt(self):
        """Verifica se o campo 'system_prompt' existe e não está vazio."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        assert "system_prompt" in prompt_data
        assert prompt_data["system_prompt"].strip()

    def test_prompt_has_role_definition(self):
        """Verifica se o prompt define uma persona (ex: "Você é um Product Manager")."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        text = prompt_text(prompt_data).lower()
        role_markers = [
            "você é um product manager",
            "product manager sênior",
            "role prompting",
            "persona",
        ]
        assert any(marker in text for marker in role_markers)

    def test_prompt_mentions_format(self):
        """Verifica se o prompt exige formato Markdown ou User Story padrão."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        text = prompt_text(prompt_data).lower()
        assert "markdown" in text
        assert "como um" in text
        assert "eu quero" in text
        assert "para que" in text

    def test_prompt_has_few_shot_examples(self):
        """Verifica se o prompt contém exemplos de entrada/saída (técnica Few-shot)."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        text = prompt_text(prompt_data).lower()
        assert "few-shot" in text or "few shot" in text
        assert "exemplo 1 - entrada" in text
        assert "exemplo 1 - saída" in text
        assert "exemplo 2 - entrada" in text
        assert "exemplo 2 - saída" in text

    def test_prompt_no_todos(self):
        """Garante que você não esqueceu nenhum `[TODO]` no texto."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        assert "TODO" not in prompt_text(prompt_data)

    def test_minimum_techniques(self):
        """Verifica (através dos metadados do yaml) se pelo menos 2 técnicas foram listadas."""
        prompt_data = load_prompts(str(PROMPT_FILE))
        techniques = prompt_data.get("techniques_applied", [])
        assert isinstance(techniques, list)
        assert len(techniques) >= 2

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
