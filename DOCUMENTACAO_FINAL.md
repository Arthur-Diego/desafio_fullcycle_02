# Documentação pessoal da solução

Esta documentação é para consulta pessoal e não faz parte dos requisitos formais do desafio.

## O que precisava ser feito

O desafio pedia a construção de um fluxo completo para trabalhar com prompts no LangSmith:

1. Baixar um prompt ruim do LangSmith Prompt Hub.
2. Salvar esse prompt em YAML dentro do projeto.
3. Criar uma versão otimizada do prompt.
4. Publicar a versão otimizada de volta no LangSmith.
5. Avaliar a qualidade do prompt usando as métricas do projeto.
6. Garantir que todas as métricas fiquem acima de 0.8.
7. Criar testes automatizados para validar a estrutura mínima do prompt.
8. Documentar o processo no README.

O caso de uso específico era transformar relatos de bugs em User Stories. O prompt final precisava produzir respostas parecidas com as referências do dataset: User Story no formato padrão, critérios de aceitação claros, contexto técnico quando necessário e mais estrutura para bugs complexos.

## Como foi feito

### 1. Pull do prompt inicial

O arquivo `src/pull_prompts.py` foi implementado para:

- usar `LANGSMITH_API_KEY`;
- fazer pull de `leonanluppi/bug_to_user_story_v1`;
- extrair `system_prompt` e `user_prompt` do objeto retornado pelo LangChain;
- salvar o resultado em `prompts/bug_to_user_story_v1.yml`.

### 2. Prompt otimizado

Foi criado o arquivo `prompts/bug_to_user_story_v2.yml`.

O prompt v2 usa:

- Few-shot Learning, com exemplos de entrada e saída;
- Role Prompting, com persona de Product Manager sênior;
- Skeleton of Thought, para estruturar internamente a análise;
- Chain of Thought privado, sem expor o raciocínio na resposta final.

O prompt também define regras para:

- bugs simples;
- bugs médios;
- bugs complexos;
- segurança;
- performance;
- cálculo de valores;
- integrações;
- mobile;
- sincronização;
- logs, endpoints, severidade e impacto de negócio.

### 3. Push para LangSmith

O arquivo `src/push_prompts.py` foi implementado para:

- carregar `prompts/bug_to_user_story_v2.yml`;
- validar campos obrigatórios;
- montar um `ChatPromptTemplate`;
- publicar `{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2`;
- enviar descrição, tags e README do prompt;
- criar o prompt como público no Hub.

### 4. Testes

O arquivo `tests/test_prompts.py` agora implementa os 6 testes exigidos:

- `test_prompt_has_system_prompt`;
- `test_prompt_has_role_definition`;
- `test_prompt_mentions_format`;
- `test_prompt_has_few_shot_examples`;
- `test_prompt_no_todos`;
- `test_minimum_techniques`.

Resultado local:

```text
6 passed
```

### 5. Documentação do desafio

O `README.md` foi substituído por uma documentação de entrega com:

- técnicas aplicadas;
- justificativa de cada técnica;
- explicação da otimização;
- como executar;
- status de validação local;
- campos para evidências do LangSmith.

## Resultado da avaliação

Depois de configurar o Hub handle público e atualizar o `.env`, o push funcionou.

Prompt publicado:

```text
arthur-santana/bug_to_user_story_v2
```

URL do prompt:

```text
https://smith.langchain.com/prompts/bug_to_user_story_v2/f910c36e?organizationId=4d769bd1-f5ac-459a-9157-65af8c70304f
```

Resultado final:

```text
Helpfulness: 0.91
Correctness: 0.86
F1-Score: 0.83
Clarity: 0.91
Precision: 0.90
Média Geral: 0.8813
Status: APROVADO
```

Projeto LangSmith:

```text
https://smith.langchain.com/projects/desafio-2-fullcycle
```

## O que falta fazer manualmente

Agora falta apenas capturar as evidências visuais pedidas no desafio:

- screenshot das métricas aprovadas;
- screenshot ou link do dataset com 15 exemplos;
- screenshot ou link de traces detalhados de pelo menos 3 exemplos.
