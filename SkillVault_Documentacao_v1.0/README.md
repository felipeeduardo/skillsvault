# SkillVault

**Documentação de produto e arquitetura — v1.0 | 26/12/2026**

> Menos complexidade. Mais inteligência.

SkillVault é uma plataforma de descoberta, personalização e distribuição de skills de IA, com foco em engenharia de contexto e em pessoas que estão começando a usar inteligência artificial. Não é um novo chatbot, nem exige que o usuário aprenda programação, YAML ou MCP antes de obter valor.

## Objetivo

Permitir que uma pessoa descreva uma necessidade, encontre uma habilidade confiável, personalize seus parâmetros, entenda como utilizá-la e a exporte para sua ferramenta de IA. O produto deve reduzir instruções repetidas e retrabalho; não promete economia fixa de tokens nem compatibilidade universal.

## Escopo da primeira entrega

- Catálogo público pesquisável, filtros e páginas de detalhes.
- 30 skills próprias ou revisadas, em português, incluindo WhatsApp, agenda, e-mail, engenharia de contexto, desenvolvimento, documentos e produtividade.
- Personalização guiada, editor Markdown, prévia e geração de contexto estruturado.
- Cadastro, login, favoritos e biblioteca privada de cópias personalizadas.
- Exportação de SKILL.md, ZIP e prompt em texto; instruções por plataforma.
- Administração editorial, validação, versões e publicação de skills.
- Integrações no MVP em modo manual/exportável: WhatsApp, Google Calendar e Gmail. Quando não houver conector autorizado, a skill orienta a preparar o conteúdo ou trabalhar com dados fornecidos. Conexões de produção e ações externas entram na fase Skill Connect.

Não há execução de LLMs ou scripts na infraestrutura do MVP. Pagamentos, marketplace, integrações gerenciadas, CLI, academia completa e benchmarks automáticos são evoluções.

## Arquitetura decidida

| Camada | Tecnologia |
|---|---|
| Web | Next.js, TypeScript, Tailwind CSS, shadcn/ui |
| API | Python 3.13 como alvo inicial, FastAPI, Pydantic |
| Dados | PostgreSQL, SQLAlchemy 2, Alembic |
| Qualidade | uv, Ruff, Pyright, Pytest |
| Ambiente | Docker Compose, GitHub Actions |
| Hospedagem pretendida | Vercel (frontend), Railway (API e banco) |

A versão exata das dependências será fixada após teste de compatibilidade. Monólito modular, sem Java ou microsserviços no MVP. Não adicionar Redis, Celery, pgvector ou serviços externos sem necessidade demonstrada.

## Navegação da documentação

| Documento | Finalidade |
|---|---|
| [AGENTS.md](AGENTS.md) | Regras para colaboradores e agentes |
| [PRODUCT_VISION.md](docs/PRODUCT_VISION.md) | Propósito, público, posicionamento e princípios |
| [PRODUCT_REQUIREMENTS.md](docs/PRODUCT_REQUIREMENTS.md) | Requisitos e critérios de aceite |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | Componentes, módulos, dados e contratos |
| [SKILL_STANDARD.md](docs/SKILL_STANDARD.md) | Formato, portabilidade e publicação |
| [CONTEXT_ENGINEERING.md](docs/CONTEXT_ENGINEERING.md) | Contexto, personalização e qualidade |
| [INTEGRATION_GUIDE.md](docs/INTEGRATION_GUIDE.md) | WhatsApp, agenda, e-mail e MCP |
| [SECURITY.md](docs/SECURITY.md) | Segurança, privacidade e permissões |
| [ROADMAP.md](docs/ROADMAP.md) | Fases e marcos de entrega |
| [BACKLOG.md](docs/BACKLOG.md) | Épicos e tarefas priorizadas |

## Estrutura planejada do monorepo

    skillvault/
    ├── README.md
    ├── AGENTS.md
    ├── docs/
    ├── skill-registry/       # futura fonte editorial
    ├── frontend/             # futuro app Next.js
    ├── backend/              # futura API FastAPI
    └── docker-compose.yml    # futuro ambiente local

Apenas os 11 documentos Markdown são entregues neste pacote. As demais pastas e arquivos são referências de planejamento, não implementação.

## Como incorporar

Extraia o ZIP na raiz do monorepo SkillVault, após conferir se já há README.md, AGENTS.md ou documentos com o mesmo nome. Em um repositório existente, revise o diff e mescle alterações em vez de sobrescrever conteúdo sem análise.

## Status e governança

Esta é a linha de base v1.0 para iniciar o desenvolvimento; requisitos, integrações e arquitetura ainda não foram implementados. O nome e a escolha Python/FastAPI foram definidos pelo responsável do projeto. Metas, limites e decisões detalhadas de implementação são propostas de trabalho para validação. Alterações de escopo devem ser registradas no backlog e refletidas nos documentos afetados.
