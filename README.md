# Pull, Otimização e Avaliação de Prompts com LangChain e LangSmith

Solução do desafio de otimização de prompts para converter relatos de bugs em User Stories usando LangChain, LangSmith Prompt Hub e métricas customizadas.

## Objetivo da Solução

O projeto implementa o fluxo completo pedido no desafio:

1. Fazer pull do prompt ruim `leonanluppi/bug_to_user_story_v1` no LangSmith Prompt Hub.
2. Salvar o prompt inicial em `prompts/bug_to_user_story_v1.yml`.
3. Criar uma versão otimizada em `prompts/bug_to_user_story_v2.yml`.
4. Fazer push público da versão otimizada para `{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2`.
5. Avaliar o prompt publicado com `src/evaluate.py`.
6. Validar a estrutura do prompt com testes automatizados em `tests/test_prompts.py`.

## Técnicas Aplicadas (Fase 2)

### Few-shot Learning

Usei exemplos explícitos de entrada e saída dentro do `system_prompt`. Os exemplos cobrem casos simples e médios:

- bug de botão de carrinho;
- bug de performance em relatório;
- bug de segurança com endpoint sem autorização.

Essa técnica foi escolhida porque o avaliador compara qualidade, completude e precisão da resposta. Exemplos ajudam o modelo a repetir o padrão esperado de User Story, critérios de aceitação e contexto técnico.

### Role Prompting

O prompt define a persona:

> Você é um Product Manager sênior especializado em transformar bug reports em User Stories acionáveis.

Essa técnica foi escolhida para direcionar a resposta para uma visão de produto, e não apenas para uma descrição técnica do bug. O modelo deve conectar impacto do usuário, valor de negócio, critérios testáveis e contexto para engenharia/QA.

### Skeleton of Thought

O prompt instrui o modelo a organizar internamente a análise em:

- impacto;
- usuário afetado;
- comportamento esperado;
- regras de aceitação;
- contexto técnico;
- riscos e edge cases.

A resposta final não expõe esse raciocínio interno. Essa técnica melhora a organização do resultado e ajuda a manter respostas consistentes para bugs simples, médios e complexos.

### Chain of Thought Privado

O prompt pede raciocínio passo a passo interno para identificar causa provável, severidade, edge cases e riscos, mas proíbe expor o raciocínio. A escolha evita respostas superficiais sem colocar texto desnecessário na saída final.

## Como o Prompt foi Otimizado

O prompt v1 tinha problemas intencionais:

- instruções vagas;
- ausência de persona clara;
- falta de exemplos;
- pouca orientação sobre formato de saída;
- duplicação do relato no system e user prompt;
- ausência de regras para edge cases;
- baixa chance de preservar detalhes técnicos do bug.

O prompt v2 corrige esses pontos com:

- separação clara entre `system_prompt` e `user_prompt`;
- formato obrigatório de User Story: `Como um... eu quero... para que...`;
- saída em Markdown;
- critérios de aceitação verificáveis;
- regras para bugs simples, médios e complexos;
- exemplos Few-shot;
- preservação explícita de endpoints, logs, navegadores, valores, limites, severidade e impacto;
- seções extras para segurança, performance, cálculos, integração, sincronização e bugs multi-componente.

## Resultados Finais

### Validação Local

Os testes obrigatórios foram implementados e executados com sucesso:

```bash
./venv/bin/pytest tests/test_prompts.py -q
```

Resultado:

```text
6 passed
```

Também foi validado que o `ChatPromptTemplate` gerado a partir do YAML usa apenas a variável esperada:

```text
['bug_report']
```

### Avaliação no LangSmith

O script `src/push_prompts.py` está implementado para publicar o prompt como público no LangSmith Hub, com descrição, tags e README do prompt.

Na validação local, o push chegou até a API do LangSmith, mas foi bloqueado porque o workspace ainda não possui um LangChain Hub handle público configurado:

```text
Cannot create a public prompt without first creating a LangChain Hub handle.
```

Para concluir, crie um handle público no LangSmith em:

```text
https://smith.langchain.com/prompts
```

Depois, configure `USERNAME_LANGSMITH_HUB` com esse handle e execute:

```bash
python src/push_prompts.py
python src/evaluate.py
```

Preencha as evidências finais abaixo depois da avaliação:

- Link público do dashboard LangSmith: `PENDENTE`
- Screenshots das avaliações: salvar em `screenshots/`
- Dataset com 15 exemplos: criado/atualizado por `src/evaluate.py`
- Tracing detalhado de pelo menos 3 exemplos: disponível no projeto LangSmith após avaliação

### Tabela Comparativa

| Item | Prompt v1 | Prompt v2 |
| --- | --- | --- |
| Persona | Genérica | Product Manager sênior |
| Formato | Pouco definido | Markdown + User Story padrão |
| Few-shot | Não possui | 3 exemplos de entrada/saída |
| Edge cases | Não possui | Regras para segurança, performance, integração, mobile, cálculos e bugs complexos |
| Critérios de aceitação | Não orienta estrutura | Critérios verificáveis em Dado/Quando/Então |
| Contexto técnico | Não preserva bem | Preserva endpoints, logs, valores, limites e severidade |
| Técnicas | Nenhuma explícita | Few-shot, Role Prompting, Skeleton of Thought, CoT privado |

## Como Executar

### 1. Criar ambiente virtual

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Crie um `.env` com base no `.env.example`.

Para OpenAI:

```env
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=sua_langsmith_api_key
LANGSMITH_PROJECT=prompt-optimization-challenge-resolved
USERNAME_LANGSMITH_HUB=seu_username_langsmith

OPENAI_API_KEY=sua_openai_api_key
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
EVAL_MODEL=gpt-4o
```

Para Gemini:

```env
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=sua_langsmith_api_key
LANGSMITH_PROJECT=prompt-optimization-challenge-resolved
USERNAME_LANGSMITH_HUB=seu_username_langsmith

GOOGLE_API_KEY=sua_google_api_key
LLM_PROVIDER=google
LLM_MODEL=gemini-2.5-flash
EVAL_MODEL=gemini-2.5-flash
```

### 3. Fazer pull do prompt inicial

```bash
python src/pull_prompts.py
```

O script baixa `leonanluppi/bug_to_user_story_v1` e salva em:

```text
prompts/bug_to_user_story_v1.yml
```

### 4. Validar o prompt otimizado

```bash
pytest tests/test_prompts.py
```

### 5. Fazer push do prompt otimizado

```bash
python src/push_prompts.py
```

O prompt será publicado como:

```text
{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2
```

### 6. Executar avaliação

```bash
python src/evaluate.py
```

Critério de aprovação:

- Helpfulness >= 0.8
- Correctness >= 0.8
- F1-Score >= 0.8
- Clarity >= 0.8
- Precision >= 0.8
- Média geral >= 0.8

## Arquivos Implementados

- `prompts/bug_to_user_story_v2.yml`
- `src/pull_prompts.py`
- `src/push_prompts.py`
- `tests/test_prompts.py`
- `README.md`

## Observações

O arquivo `.env` não deve ser commitado. As chaves são lidas apenas por variáveis de ambiente em tempo de execução.
