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

As versões resolvidas estão em backend/uv.lock e frontend/package-lock.json. Monólito modular, sem Java ou microsserviços no MVP. Não adicionar Redis, Celery, pgvector ou serviços externos sem necessidade demonstrada.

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

## Desenvolvimento local — Fase 0

A documentação de trabalho fica na raiz e em `docs/`. O pacote original em
`SkillVault_Documentacao_v1.0/` permanece intacto como referência histórica.
A pasta `skill-registry/` está reservada para uma fase futura.

### Inicialização com Docker Compose

Use Docker com Compose v2 ou superior. Na raiz, apenas na primeira execução,
crie o arquivo local com uma senha aleatória. Não substitua um .env existente.

```sh
test -f .env || sed "s/troque_por_uma_senha_local/$(openssl rand -hex 24)/" .env.example > .env
docker compose up --build -d --wait
docker compose exec api alembic upgrade head
docker compose ps
curl -fsS http://127.0.0.1:8000/api/v1/health/live
curl -fsS http://127.0.0.1:8000/api/v1/health/ready
```

Abra [a página inicial](http://127.0.0.1:3000) ou [o OpenAPI interativo](http://127.0.0.1:8000/docs).
Os dois GETs retornam HTTP 200 com `{"status":"ok"}` em operação normal.
Live verifica o processo. Ready consulta PostgreSQL e retorna 503 com código,
mensagem e identificador em caso de erro. A revisão 0001 registra apenas
a linha de base do Alembic. Migrations são explícitas.

Use `docker compose logs api web db` para diagnóstico e `docker compose down`
para parar preservando o volume. O PostgreSQL 17 usa 127.0.0.1:55432 no host
e db:5432 na rede interna. As credenciais do volume são definidas na primeira
inicialização. Alterar .env sozinho não muda a senha de um banco existente.

### Verificações locais

Com o Compose ativo, use uv 0.14.0, Python 3.13 (gerenciado pelo uv),
Node.js 24 e npm. Execute na raiz.

```sh
(
  cd backend
  export UV_ENV_FILE=../.env
  uv sync --locked
  uv run ruff check .
  uv run pyright
  uv run alembic check
  uv run pytest -q
)
(
  cd frontend
  npm ci
  npm run lint
  npm run typecheck
  npm run build
  npm test
)
```

Pytest usa o banco local e simula uma falha de conexão. O teste da web consulta
o servidor ativo na porta 3000. O workflow de CI repete as verificações em
push e pull request, com banco novo e build do Next.js dentro da imagem.

Para desenvolvimento com recarga, execute `docker compose stop api web`,
mantenha o banco ativo e abra dois terminais na raiz após instalar as dependências.

```sh
cd backend && uv run --env-file ../.env uvicorn app.main:app --reload
```

```sh
cd frontend && npm run dev
```

## Status e governança

A fundação técnica foi validada localmente. O aceite da linha de base e das
pendências do [backlog](docs/BACKLOG.md) cabe ao responsável. O escopo do MVP
descrito acima permanece planejado. Alterações de escopo devem ser registradas
no backlog e refletidas nos documentos afetados.
