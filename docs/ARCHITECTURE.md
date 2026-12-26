# Arquitetura técnica — SkillVault v1.0

[Índice](../README.md) · [Segurança](SECURITY.md)

## Decisões fundamentais (ADR inicial)

- ADR-001: Python + FastAPI, confirmado pelo responsável. Java/Spring Boot é alternativa futura, sem arquitetura híbrida. Motivo: agilidade e ecossistema de IA.
- ADR-002: monólito modular; evitar microserviços enquanto uma implantação única atender.
- ADR-003: PostgreSQL como fonte de verdade de metadados, usuários, versões publicadas e cópias. Git é fonte dos pacotes editoriais de entrada, não fonte concorrente de runtime.
- ADR-004: nenhuma chamada de LLM ou execução de scripts em produção no MVP. Personalização e exportação determinísticas.
- ADR-005: integrações reais isoladas por adapters na evolução; MVP trabalha com guias e exportação.

## Topologia pretendida

    Navegador
       │ HTTPS
       ▼
    Next.js / TypeScript (Vercel)
       │ HTTPS / API REST
       ▼
    FastAPI (Railway) ───── PostgreSQL (Railway, rede privada)
       │
       └── futuros adapters de provedores / MCP (desativados no MVP)

Ambiente local: Docker Compose para banco e serviços conforme necessidade. CI com GitHub Actions. Python 3.13 proposto; uv e lockfile; versões de Next.js e bibliotecas serão fixadas após compatibilidade. Tailwind CSS, shadcn/ui, Pydantic, SQLAlchemy 2, Alembic, Pytest, Ruff e Pyright.

## Módulos e responsabilidades

| Módulo | Responsabilidade |
|---|---|
| auth/users | Identidade, sessões, papéis e conta |
| catalog | Categorias, tags, descoberta, consulta de versão pública |
| skills | Metadados, parâmetros, conteúdo, revisão e publicação |
| context | Composição determinística, validação e perfis futuros |
| workspace | Favoritos e cópias privadas |
| exports | Renderização, sanitização e empacotamento |
| admin | Gestão editorial e auditoria |
| integrations | Contratos de dependências/compatibilidade; adapters reais futuros |

Cada módulo separa domínio, aplicação e infraestrutura quando houver complexidade suficiente. Rotas dependem de casos de uso; casos de uso dependem de interfaces de repositório/adapters, não diretamente de HTTP. Compartilhar apenas tipos e utilidades genuinamente comuns. Transações de publicação e gravação pertencem ao serviço de aplicação.

## Estrutura futura

    backend/
      app/
        main.py
        core/
        modules/{auth,users,catalog,skills,context,workspace,exports,admin}/
      migrations/
      tests/{unit,integration}/
    frontend/
      app/                 # App Router
      features/
      components/
      lib/
      tests/
    skill-registry/        # revisão editorial, cada skill em diretório próprio
    docs/

Nenhuma pasta de aplicação, configuração ou código foi criada nesta entrega documental.

## Modelo lógico de dados

| Entidade | Campos / relações essenciais |
|---|---|
| User | UUID, email único normalizado, password hash ou identidade federada, role, created_at |
| Category | UUID, slug único, nome, descrição |
| Skill | UUID, slug único, category_id, owner editorial, estado |
| SkillVersion | UUID, skill_id, semver, locale, status, manifest, skill_md, checksum, author, license, published_at; unique(skill_id, version) |
| SkillFile | version_id, caminho relativo, tamanho, checksum, conteúdo BYTEA inicialmente; chave única por caminho/versão |
| SkillParameter | versão, chave, tipo, obrigatoriedade, default, regras |
| Compatibility | versão, ferramenta, modo, estado de validação, tested_at |
| Favorite | user_id, skill_id; chave composta |
| UserSkill | UUID, user_id, origem skill_version_id, nome, conteúdo e parâmetros privados, revision, timestamps |
| AuditEvent | actor_id, ação, alvo, resultado, timestamp, correlation_id; sem conteúdo ou segredos |
| DownloadEvent | versão, formato e data; agregado ou identificador pseudônimo quando necessário |

Tags por relação N:N. Usar UUID e timestamps UTC. Categorias são gerenciáveis sem alterar código. Manifests e configurações variáveis podem usar JSONB com validação de esquema. Índices em slug, FK, status, categoria, pesquisa textual e ordenações usuais. Guardar arquivos pequenos em PostgreSQL com limites; object storage somente quando volume/backup justificar. Publicação importa pacote editorial em transação e calcula checksum. Publicação/revogação explícita; nada de sincronização silenciosa. Conflitos de edição privada usam revisão otimista (HTTP 409).

## Contratos de API propostos (não implementados)

Prefixo /api/v1; JSON UTF-8, paginação limit/offset com limite máximo 100, filtros explícitos, respostas tabuladas no OpenAPI.

| Método e caminho | Acesso |
|---|---|
| GET /categories | público |
| GET /skills?q=&category=&type=&limit=&offset= | público, apenas publicadas |
| GET /skills/{slug} | público |
| GET /skills/{slug}/versions/{version} | público, versão disponível |
| GET /skills/{slug}/versions/{version}/export?format=zip | público, download |
| POST /skills/{slug}/versions/{version}/preview | público, parâmetros validados |
| POST /auth/register, /auth/login, /auth/logout | conforme operação |
| POST /auth/recovery, /auth/reset | público, controlado |
| GET /users/me | autenticado |
| GET/POST /me/favorites | autenticado |
| DELETE /me/favorites/{skill_id} | proprietário |
| GET/POST /me/skills | autenticado |
| GET/PATCH/DELETE /me/skills/{id} | proprietário |
| GET /me/skills/{id}/export | proprietário |
| POST /admin/skills | editor/admin |
| POST /admin/skills/{id}/versions | editor/admin |
| POST /admin/versions/{id}/publish ou /revoke | papel autorizado |
| GET /health/live e /health/ready | monitoramento, sem detalhes sensíveis |

Retornar códigos HTTP coerentes (400/422, 401, 403, 404, 409, 429, 5xx). Erro padronizado com code, message, detalhes de validação permitidos e request_id. Não revelar existência de recurso privado a terceiros. Documentar auth e formatos antes de implementar. Rotas web: /, /skills, /skills/[slug], /builder/[slug], /context, /library, /login, /admin.

## Fluxos

**Publicação:** editor → validação do pacote → revisão/licença → transação de versão imutável e arquivos → atualização da versão pública → busca e download.

**Personalização/exportação:** versão fixa → valores validados → substituição controlada em campos declarados → prévia determinística → verificação de arquivos → download temporário ou gravação de cópia privada. Nenhum segredo vai ao pacote.

**Escala:** começar com índices, paginação, pool de conexões, compressão e cache HTTP apenas para conteúdo público. Medir p95, erros, CPU, memória, tamanho do banco e custo. Adicionar armazenamento de objetos quando arquivos crescerem; Redis se cache medido justificar; worker durável para tarefas longas recorrentes; separar serviço somente após evidência de gargalo, isolamento ou autonomia.

## Testes e operação

Unitários para validação, composição, versões e permissões; integração com PostgreSQL real em ambiente de teste, migrations desde banco vazio e atualização; contrato API; E2E da jornada; testes de ZIP e autorização. CI não usa segredos de produção. Backups, restauração, rollback de deploy compatível com migrations e monitoramento de erros/latência. Sem SLA comercial até validação.
