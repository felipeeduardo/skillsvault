# Padrão de skills — SkillVault v1.0

[Índice](../README.md) · [Engenharia de contexto](CONTEXT_ENGINEERING.md)

## Formato e compatibilidade

Adotar o padrão aberto [Agent Skills](https://agentskills.io/home), com SKILL.md contendo frontmatter YAML (name, description) e instruções Markdown. Documentação oficial: [especificação](https://agentskills.io/specification). Antes de implementar validadores, conferir versão vigente e testes de compatibilidade com cada cliente. Metadados adicionais pertencem ao SkillVault e não devem ser exigidos pelo agente externo.

    smart-calendar/
    ├── SKILL.md              # obrigatório
    ├── skillvault.json       # obrigatório para o registry; extensão própria
    ├── references/           # opcional
    ├── assets/               # opcional
    ├── scripts/              # reservado para futuro; não executado no MVP
    └── examples/             # exemplos sintéticos (extensão editorial)

## Categorias e tipos

Instruction: procedimento textual. Context: referências estruturadas. Tool: depende de ferramenta autorizada; fallback explícito. Workflow: combina procedimentos/ferramentas; declarar dependências. Uma skill pode evoluir de manual para integrada sem alterar sua identidade, com mudança de versão e documentação de permissões.

### Exemplo ilustrativo de SKILL.md (não é uma skill publicada)

    ---
    name: smart-calendar
    description: Organiza compromissos fornecidos, identifica conflitos e prepara propostas de eventos para revisão.
    metadata:
      version: "1.0.0"
      locale: pt-BR
    ---
    # Smart Calendar

    ## Quando usar
    Planejar o dia ou a semana a partir dos compromissos informados.

    ## Entradas
    Período, fuso horário, lista de eventos, duração e preferências.

    ## Procedimento
    1. Confirme datas ambíguas e informações faltantes.
    2. Normalize os horários no fuso informado.
    3. Identifique sobreposições e considere intervalos de deslocamento.
    4. Sugira alternativas e apresente a proposta para revisão.
    5. Se houver conexão autorizada, peça confirmação antes de escrever.
       Sem conexão, produza apenas proposta para inserção manual.

    ## Restrições
    Não invente eventos, não afirme que houve sincronização, não
    altere compromissos sem confirmação.

    ## Saída
    Agenda em tabela, conflitos, sugestões e próximos passos.

O exemplo é documental: não contém código de aplicação nem integração ativada.

## Manifesto próprio: skillvault.json

| Campo | Regra editorial |
|---|---|
| schema_version | versão do manifesto, inicialmente 1 |
| slug | corresponde ao nome e diretório |
| title | nome amigável |
| version | SemVer, igual à versão editorial |
| locale | BCP 47, inicialmente pt-BR |
| category, tags | categorias válidas, tags normalizadas |
| type | instruction, context, tool ou workflow |
| difficulty | beginner, intermediate ou advanced |
| author, license, provenance | autoria, licença/SPDX quando aplicável, origem verificável |
| parameters | lista de definição de campos: key, label, type, required, default, choices, max_length |
| dependencies | nome, fornecedor opcional, finalidade, obrigatoriedade e instruções |
| permissions | capacidades mínimas declaradas, sem tokens |
| compatibility | plataforma, modo, status, versão e data de teste se testada |
| limitations, usage_examples | limites e exemplos revisados |
| requires_confirmation | verdadeiro para ações externas de escrita; confirmação real cabe ao executor |

O manifesto não é autorização de acesso; o agente e o provedor aplicam as permissões reais. Tokens, chaves, dados pessoais e credenciais nunca são valores de exemplo.

## Regras de validação

- Diretório e name coincidem; nomes em minúsculas ASCII com dígitos e hífens, sem separadores repetidos ou nas extremidades, máximo editorial de 64 caracteres; description clara, não vazia, máximo de 1024 caracteres. Confirmar limites com especificação antes da implementação.
- UTF-8; frontmatter YAML seguro sem tags arbitrárias, chaves duplicadas ou aliases abusivos.
- Conteúdo inclui finalidade, quando usar, entradas, passos, limites, saída esperada, fallback e exemplos. Referências com caminhos relativos e links resolvíveis.
- Parâmetros tipados (string, enum, integer, boolean) com tamanho e lista permitida. Substituir somente placeholders declarados em áreas previstas, escapar conforme formato, nunca avaliar expressões.
- Não incluir scripts executáveis, binários, links simbólicos, caminhos absolutos ou arquivos com segredos no MVP; propor limites iniciais de 50 arquivos, 1 MiB por arquivo e 5 MiB descompactado por pacote.
- Licença permite distribuição e adaptação; quando não houver licença ou autoria confirmada, bloquear publicação.
- Hash SHA-256 do conteúdo publicado e manifesto; exportação de pacote editorial reproduzível com ordenação definida.
- Prévia Markdown sanitizada; arquivos privados não podem vazar por busca, exportação ou logs.

## Portabilidade e exportação

1. Prompt: instruções necessárias em texto, sem exigir arquivo externo; incluir referência resumida somente se necessário e permitido.
2. SKILL.md: arquivo principal para cliente compatível, informar dependências ausentes.
3. ZIP: diretório raiz da skill com arquivos e referências necessárias, sem credenciais.
4. Compatibilidade: status testado, não testado ou incompatível, além de modo manual, nativo ou integração externa. Não inferir suporte por nome de fornecedor.

Para ferramentas sem suporte nativo, copiar prompt ou carregar conteúdo conforme guia. Nem todo host aceita scripts, MCP ou pacotes.

## Versionamento e ciclo editorial

Rascunho → validado → revisão humana → publicado → arquivado ou revogado. SemVer: patch corrige sem mudar comportamento esperado; minor acrescenta compatibilidade ou recursos não quebrantes; major altera contrato. Versões publicadas não são sobrescritas. Revogação bloqueia exportações futuras, notifica usuários quando viável e não cancela cópias locais já baixadas. Cópias privadas não atualizam automaticamente.

Gate de publicação: estrutura e licença válidas, segurança revisada, pelo menos dois casos positivos e dois negativos/limites, documentação adequada ao público, compatibilidade rotulada e aprovação editorial registrada. Para cada teste, registrar ambiente, versão, entrada sintética, resultado esperado/observado e data. Se um teste não foi executado, não marcar compatibilidade como testada.

## Catálogo de lançamento (30 skills propostas)

| Categoria | Skills |
|---|---|
| Comunicação (4) | WhatsApp Assistant; Respostas profissionais; Email Assistant; Resumo de conversas |
| Agenda e produtividade (5) | Smart Calendar; Planejamento semanal; Organizador de reuniões; Gestor de tarefas; Personal Assistant manual |
| Engenharia de contexto/prompt (5) | Context Builder; Context Optimizer; Context Validator; Prompt Builder; Prompt Optimizer |
| Desenvolvimento (5) | Code Review; Software Architect; Java Expert; Python Expert; Unit Test Generator |
| Documentos e dados (4) | Resumo de PDF; Data Analyst; CSV Analyzer; Gerador de relatórios |
| Finanças (2) | Raio X de faturas; Classificador de despesas |
| Marketing, gestão e educação (5) | Social Media Creator; Proposta comercial; Tech Lead Assistant; Plano de estudos; Tutor de IA |

O Raio X deve trabalhar com arquivos fornecidos, sem acesso bancário. Personal Assistant manual não envia mensagens. Expansão: RH, vendas, design, pesquisa, automações, agentes MCP, Google Drive, GitHub, Notion, Outlook, Slack e outros conforme demanda e revisão.
