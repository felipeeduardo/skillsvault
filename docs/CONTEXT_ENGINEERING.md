# Engenharia de contexto — SkillVault v1.0

[Índice](../README.md) · [Padrão de skills](SKILL_STANDARD.md)

## Princípio

Prompt engineering define uma solicitação e formato; context engineering seleciona, organiza e entrega as informações necessárias à tarefa; uma skill empacota conhecimento procedural reutilizável. MCP pode disponibilizar ferramentas e fontes, mas não substitui o trabalho de seleção de contexto.

O objetivo é contexto mínimo suficiente, relevante e atual, não simplesmente textos menores. Tokens podem aumentar se a tarefa exigir mais informação; qualidade e segurança precedem compactação.

## Modelo de contexto

| Bloco | Conteúdo |
|---|---|
| Objetivo | tarefa, pergunta, entregável e condição de sucesso |
| Perfil | papel, preferências relevantes, idioma, nível técnico |
| Entradas | dados fornecidos, parâmetros e referências identificadas |
| Procedimento | passos fixos da habilidade |
| Restrições | limites de ação, escopo, fontes, permissões declaradas |
| Saída | formato, unidades, idioma e critérios |
| Incertezas | informações faltantes, hipóteses e necessidade de confirmação |

O perfil é opcional. Não exigir nome, documentos pessoais ou informações sensíveis para tarefas genéricas. Dados de contexto pertencem ao usuário; não integrar automaticamente sua biblioteca pessoal a um perfil global.

## Composição no MVP

1. Carregar a versão da skill e suas definições de parâmetros.
2. Validar entradas, tipos e limites; apontar campos ausentes.
3. Selecionar apenas os blocos necessários ao objetivo; referências por escolha explícita, não por busca semântica.
4. Distinguir instruções fixas, preferências do usuário e conteúdo não confiável (documentos, conversas, páginas).
5. Renderizar deterministicamente em Markdown com separadores e origem; sem avaliação de expressão ou execução de script.
6. Mostrar prévia editável e permitir remover contexto irrelevante.
7. Exportar a versão personalizada (sem credenciais) ou salvar cópia privada mediante solicitação.

Não enviar automaticamente conteúdo a um LLM. Um perfil reutilizável persistido separadamente é P1, opt-in, com controle de edição e exclusão. O servidor aplica políticas de autorização fora de qualquer texto de prompt; instruções dentro do contexto não alteram permissões.

## Carregamento progressivo

Clientes compatíveis com Agent Skills podem descobrir por metadados, carregar SKILL.md conforme necessidade e consultar referências específicas depois. Esse comportamento depende do host, não é assegurado pelo SkillVault. Em modo prompt manual, fornecer uma alternativa autocontida ou instruir o usuário a incluir somente os anexos necessários.

## Exemplo de personalização

**Entrada original:** "Organize minha agenda".  
**Contexto mínimo:** período de amanhã; fuso America/Recife; compromissos fornecidos; preferência de intervalos de 15 minutos.  
**Restrições:** não criar ou alterar eventos; perguntar se datas estiverem incompletas; não inventar disponibilidade.  
**Saída:** tabela com início, fim, conflitos e sugestões.

A skill torna o problema verificável, reduz ambiguidades e dá ao usuário um próximo passo. Se a agenda não foi disponibilizada, solicitar informações, em vez de inventar compromissos.

## Eficiência de tokens

MVP: fornecer orientação educativa, sem alegar economia numérica. P1: contagem local com tokenizer/modelo identificado e ressalva sobre mensagens auxiliares, cache e chamadas de ferramenta. Contagem de caracteres não é contagem de tokens.

Futuro: benchmark controlado pareando mesma tarefa, modelo/versão, configuração e conjunto de entradas. Comparar baseline (prompt usual) com skill otimizada; registrar tokens de entrada/saída, chamadas de ferramenta, custo efetivo quando conhecido, latência, tentativas, taxa de sucesso e relevância. Rodar casos suficientes, repetir para variabilidade, avaliar resultado por rubrica. Relatar ganhos, perdas e incertezas. Não otimizar removendo condições de segurança ou requisitos essenciais.

## Rubrica de qualidade

Pontuar 0 (falha), 1 (parcial), 2 (satisfeito) em: adequação ao objetivo, clareza para iniciante, suficiência e relevância do contexto, fidelidade às fontes, completude da saída, portabilidade, controle de ações e privacidade. Aprovação editorial proposta: todas as dimensões de segurança e fidelidade com 2, nenhuma dimensão com 0; registrar exceções justificadas e revisão humana.

Trilhas futuras: compressão assistida, recuperação seletiva de referências, versionamento de perfis, avaliação automatizada e integração com fontes consentidas. Só introduzir modelos após evidência de benefício.
