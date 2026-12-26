# Backlog inicial — SkillVault v1.0

[Índice](../README.md) · [PRD](PRODUCT_REQUIREMENTS.md) · [Roadmap](ROADMAP.md)

## Fase 0 — 26/12/2026

| ID | Estado | Evidência e pendências |
|---|---|---|
| SV-001 | Validado | Revisados os 11 documentos e ADR-001 a ADR-005. Responsável autorizou o avanço para a Fase 1. As decisões editoriais em aberto continuam listadas abaixo. |
| SV-002 | Validado localmente | API e web saudáveis no Compose, dois GETs de saúde com HTTP 200 e teste da página aprovado. |
| SV-003 | Validado | PostgreSQL 17 vazio migrado até 0001, alembic check sem diferenças, 2 testes Python e 1 web aprovados, Ruff, Pyright, ESLint, TypeScript e builds aprovados. O responsável confirmou a execução bem-sucedida do workflow no GitHub Actions. |

## Fase 1 — Library

O responsável confirmou as validações da entrega anterior e autorizou a continuidade.
M1 atingido localmente em 26/12/2026. O responsável aprovou a publicação de
[Organizar notas 1.0.0](REVISAO_ORGANIZAR_NOTAS.md), de autoria SkillVault, sob CC BY 4.0.
Compatibilidade com ferramentas externas permanece não testada.

| ID | Estado | Evidência e pendências |
|---|---|---|
| SV-004 | Validado localmente | Migração 0002, índices, chaves estrangeiras e teste de unicidade no PostgreSQL. |
| SV-005 | Validado localmente | Validação local de diretório, YAML, manifesto, caminhos, limites e SHA-256. Pacote aprovado conferido contra a versão e o checksum registrados. |
| SV-007 | Validado localmente | Busca combinada, paginação e isolamento de versões por estado cobertos no PostgreSQL. |
| SV-008 | Homologado localmente | Início, catálogo, filtros e detalhes implementados. Busca e filtros verificados via HTTP. O responsável homologou a experiência publicada. A avaliação formal de acessibilidade continua em SV-021. |
| SV-009 | Validado localmente | Downloads da versão aprovada pelo Next.js conferidos contra o pacote original em prompt, Markdown e ZIP. |

Por decisão do responsável, SV-006 e SV-011 ficam na Fase 2 e apenas a primeira skill aprovada foi publicada localmente. Dados sintéticos ficam restritos aos testes com rollback. Demais itens planejados.

## Fase 2 — Conta e administração editorial

A Fase 1 foi homologada pelo responsável em 26/12/2026. O primeiro incremento
da Fase 2 cobre [SV-011](AUTH.md). Cadastro, login, logout, sessões, limites,
recuperação assistida e controles de papéis foram testados localmente.
O responsável homologou SV-011 e SV-006 e autorizou o avanço para SV-012.

| ID | Estado | Evidência e pendências |
|---|---|---|
| SV-011 | Homologado localmente | Conta e sessão validadas pelo responsável. |
| SV-006 | Homologado localmente | API e painel editorial, provisionamento local, migração 0004 e auditoria. Testes de permissões, publicação, versões e revogação com rollback. Painel validado pelo responsável. |
| SV-012 | Homologado localmente | Migração 0005, biblioteca privada, inclusão e remoção idempotentes. Testes com duas contas, mudança de versão pública e revogação. Interface homologada pelo responsável. Cópias privadas seguem em SV-016. |
| SV-013 | Homologado localmente | Formulário público, quatro tipos de campo, padrões, limites e prévia temporária. Exemplo separado do catálogo por escolha do responsável. Prévia da versão 1.0.0 idêntica ao prompt original e ZIP preservado no teste parametrizado. O responsável homologou o Builder. |
| SV-014 | Homologado localmente | Editor temporário, validação do cabeçalho YAML, prévia isolada e cópia de Markdown. Prévia de Organizar notas conferida no navegador. Editor homologado pelo responsável. Persistência privada prevista na SV-016. |
| SV-015 | Homologado localmente | Composição com ou sem skill, seleção de blocos, parâmetros tipados, prévia editável, cópia e download Markdown. Composição e download homologados pelo responsável. |
| SV-016 | Validado localmente | Migração 0006 e cópias privadas com versão de origem, edição, exportação, exclusão e controle de revisão. Isolamento entre contas validado com rollback. Ciclo HTTP dos três formatos verificado com conta sintética removida ao final. Homologação visual pendente. |

## Prioridades e dependências

 P0 = lançamento; P1 = refinamento; F = futuro. Estimativas relativas S/M/L (pequeno/médio/grande) não correspondem a horas. Dividir L antes de uma sprint. Dependências são IDs de itens.

| ID | Pri. | Épico / entrega | Esf. | Dep. | Aceite / requisito |
|---|---|---|---|---|---|
| SV-001 | P0 | Fundação: revisar docs e decisões | S | — | Responsável aprova linha de base e pendências |
| SV-002 | P0 | Fundação: scaffold monorepo Next/FastAPI | M | 001 | Apps inicializam localmente; RNF-07 |
| SV-003 | P0 | Fundação: PostgreSQL, migrations e CI | M | 002 | Banco vazio migra, lint/tipos/testes/build; RNF-07 |
| SV-004 | P0 | Catálogo: entidades, categorias, versões | M | 003 | Restrições e índices; RF-01/10 |
| SV-005 | P0 | Registry: parser e validação de pacote | L | 004 | Fixtures válidas e inválidas, limites e checksum; RNF-05/08 |
| SV-006 | P0 | Admin: rascunho/revisão/publicação/revogação | L | 005,011 | Versão imutável e revogada inacessível; RF-10 |
| SV-007 | P0 | API catálogo e pesquisa | M | 004 | Filtros combinados, paginação e status publicado; RF-01/02 |
| SV-008 | P0 | UI landing, catálogo e detalhe | L | 007 | Responsiva, estados vazios e compatibilidade; RF-01/02/03 |
| SV-009 | P0 | Exportação prompt, Markdown, ZIP | M | 005,007 | Download por versão válida, estrutura validada; RF-04 |
| SV-010 | P0 | Guias de uso por ferramenta | M | 008,009 | Instalação/manual e limites explícitos; RF-15/16 |
| SV-011 | P0 | Auth: cadastro, login, recuperação, logout, RBAC | L | 003 | Sessões, rate limit e papéis testados; RF-08 |
| SV-012 | P0 | Favoritos e biblioteca privada | M | 011,007 | Isolamento de proprietário e exclusão; RF-09 |
| SV-013 | P0 | Builder e parâmetros tipados | L | 005,009 | Prévia, campos válidos e erros legíveis; RF-05 |
| SV-014 | P0 | Editor Markdown e prévia segura | M | 013 | Sem XSS, erros de frontmatter; RF-06 |
| SV-015 | P0 | Context Studio determinístico | M | 013 | Blocos relevantes e exportação; RF-07 |
| SV-016 | P0 | Cópias privadas personalizadas | M | 012,014,015 | Origem, revisão otimista, exportação e exclusão; RF-09 |
| SV-017 | P0 | Conteúdo: WhatsApp, agenda e e-mail | M | 005 | Testes positivos/negativos, fallback manual; RF-12/13/14 |
| SV-018 | P0 | Conteúdo: 27 skills adicionais | L | 005,017 | 30 no total, revisão e licença; RF-11 |
| SV-019 | P0 | Segurança: revisão e testes de acesso/ZIP/XSS | L | 006,016,018 | Sem falhas críticas abertas; RNF-01/08 |
| SV-020 | P0 | Operação: logs, backups, restore e privacidade | M | 003,011,019 | Restauração validada, exclusão e logs mínimos; RNF-02/06 |
| SV-021 | P0 | E2E, acessibilidade e medição de desempenho | L | 010,016,018,020 | Critérios PRD e relatórios; RNF-03/04 |
| SV-022 | P0 | Homologação com iniciantes e release | M | 021 | Jornada testada, feedback priorizado; aceite MVP |
| SV-023 | P1 | Perfil de contexto opt-in e versões privadas | M | 022 | Editar, excluir, comparar; RF-17 |
| SV-024 | P1 | Estimador de tokens | M | 022 | Modelo/tokenizer, limites e comparação identificados; RF-18 |
| SV-025 | F | Spike de Calendar OAuth (leitura) | M | 022 | Sandbox, escopo mínimo e revogação; RF-19 |
| SV-026 | F | Calendar escrita confirmada | L | 025 | Preview, timezone, idempotência e falhas; RF-19 |
| SV-027 | F | Spike Gmail e rascunhos/envio controlado | L | 025 | Escopos, revisão, confirmação; RF-19 |
| SV-028 | F | Spike WhatsApp Business / Twilio | L | 025 | Conta elegível, templates, webhook e consentimento; RF-19 |
| SV-029 | F | MCP e Personal Assistant conectado | L | 026,027,028 | Ferramentas autorizadas, fallback, ações separadas; RF-20 |
| SV-030 | F | Outlook e demais integrações | L | 029 | Cada conector passa pelo gate de segurança |
| SV-031 | F | Expansão editorial 100/500/1.000 skills | L | 022 | Qualidade, feedback e revisão sem duplicatas |
| SV-032 | F | Benchmark, academia e internacionalização | L | 022,024 | Método comparável, trilhas e tradução |
| SV-033 | F | Assinaturas, marketplace, CLI, workspaces | L | 022 | Validar demanda e modelo de receita antes de implementar; RF-21 |

## Ordem de execução sugerida

Sprint 0: 001–003. Sprint 1: 004, 005, 007, 008 e 009 em função das dependências; 017 pode começar após 005. Sprint 2: 011, 006, 010, 012–015 e início de 018. Sprint 3: 016, 018–022. Uma sprint pode ser replanejada conforme esforço real; não iniciar 022 com pendências críticas. Itens P1/F somente após gate do MVP e aprovação de prioridade.

## Templates de tarefa

Cada tarefa deve ter objetivo, requisito associado, prioridade, dependências, escopo explícito, critérios Given/When/Then, testes, risco e decisão. Exemplo SV-016: dado usuário A autenticado e cópia privada de A, quando B tenta consultar ou exportar seu ID, então recebe resposta sem conteúdo e o evento não revela o recurso; quando A edita com revisão desatualizada, recebe conflito; quando A exclui, deixa de listar/exportar.

## Pendências de decisão

- Aprovar domínio, identidade visual e nomenclatura editorial (sem alegar verificação de registro/marca).
- Confirmar distribuição das 30 skills e licença própria inicial.
- Versões da fundação fixadas nos lockfiles. Sessões opacas em PostgreSQL implementadas para desenvolvimento local.
- Aprovar retenção, política de privacidade e contatos operacionais.
- Definir ferramentas de IA prioritárias para verificação real de compatibilidade.
- Após MVP: escolher provedor WhatsApp, validar custos, política de OAuth e modo MCP.
- Definir métricas de lançamento, coorte do piloto e capacidade editorial.

Alterações de escopo exigem revisão do PRD, roadmap e backlog. Não marcar itens concluídos sem evidência, testes e aceite.
