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

## Desenvolvimento local — Fase 2

A documentação de trabalho fica na raiz e em `docs/`. O pacote original em
`SkillVault_Documentacao_v1.0/` permanece intacto como referência histórica.
A pasta `skill-registry/` contém pacotes editoriais e o registro de aprovações.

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
a linha de base do Alembic. A revisão 0002 cria o catálogo e a 0003 adiciona contas e sessões e a 0004 registra auditoria editorial. A 0005 cria os favoritos e a 0006 cria as cópias privadas. Migrations são explícitas.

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
cd backend && SV_LOCAL_HTTP=1 uv run --env-file ../.env uvicorn app.main:app --reload
```

```sh
cd frontend && npm run dev
```

## Minha conta

Após aplicar as migrations, abra [Minha conta](http://127.0.0.1:3000/login).
Use sempre o mesmo host durante a sessão. Os cookies de localhost e 127.0.0.1
são separados. O catálogo e os downloads continuam públicos.

Para recuperar o acesso local, escolha **Esqueci minha senha**. Após verificar
a identidade do solicitante, o operador executa em um terminal privado na raiz

```sh
cd backend && uv run --env-file ../.env python -m app.modules.auth.recovery
```

Informe o e-mail quando solicitado. Use o código uma única vez na tela de
redefinição em até 15 minutos a partir do pedido. Não compartilhe a saída
do terminal nem cole o código em logs. Não há envio automático de e-mail.
O [contrato de autenticação](docs/AUTH.md) descreve as proteções e os limites.

## Skill Builder

Abra o [exemplo interativo](http://127.0.0.1:3000/builder), informe o tema
e ajuste as opções. Selecione **Gerar prévia** e depois **Copiar prompt**.
Alterar um campo descarta a prévia anterior. **Restaurar padrões** repõe os
valores iniciais. O exemplo é independente do catálogo e não exige conta.

Em uma skill publicada, abra o Builder pela página de detalhes. A versão
1.0.0 de Organizar notas não declara campos e permite conferir o prompt original.
A prévia envia os dados à API local sem gravá-los no banco ou alterar o pacote.
Ela não executa o prompt. Evite incluir dados sensíveis.

Para editar o manifesto de um novo pacote, declare cada campo em `parameters`.
Por exemplo, para o marcador `{{tema}}` no corpo de SKILL.md, use

```json
[{"key":"tema","type":"string","label":"Tema","required":true,"max_length":120}]
```

São aceitos string, enum com choices, integer com limites opcionais minimum e
maximum, e boolean. Use default para o valor inicial. Até 40 campos e 100
ocorrências são aceitos. Marcadores são literais, sem expressões ou substituição
recursiva. O cabeçalho YAML não aceita marcadores. A rota pública
`POST /api/v1/skills/{slug}/versions/{version}/preview` recebe
`{"values":{"tema":"Planejamento"}}` e retorna `text` ou erros por campo (422).

## Editor Markdown

Nos detalhes ou no Builder, escolha **Editar Markdown em modo avançado**.
O [editor de Organizar notas](http://127.0.0.1:3000/editor/organizar-notas)
abre o SKILL.md publicado, sem transportar valores do formulário. A edição
fica na página até você sair. Use **Validar e visualizar** após alterar o texto
e **Copiar Markdown** para levar a versão completa, incluindo o cabeçalho YAML.
**Restaurar original** descarta as mudanças após confirmação.

A API pública `POST /api/v1/editor/preview` recebe o campo `markdown` em JSON.
Ela valida name, description e o corpo, aceita até 1 MiB de texto UTF-8 e devolve
HTML para uma prévia isolada. Erros de validação retornam 422 com mensagem
e linha quando disponível. O texto é processado localmente sem gravação.
HTML incorporado, imagens e links permanecem inativos na prévia. O texto
copiado preserva a fonte digitada. Revise-o antes de usar em outra ferramenta.

## Context Studio

Abra o [Context Studio](http://127.0.0.1:3000/context) para começar só com um
objetivo ou escolha **Usar no Context Studio** nos detalhes de uma skill.
O [exemplo com Organizar notas](http://127.0.0.1:3000/context?skill=organizar-notas)
inclui a versão pública atual. Desmarque a skill para remover o procedimento.

1. Descreva o objetivo. Perfil, material de referência, restrições, formato
   e dúvidas são opcionais. Deixe em branco os blocos irrelevantes.
2. Se a skill tiver parâmetros obrigatórios, preencha-os. Selecione **Gerar contexto**.
3. Revise o Markdown, edite o resultado e copie ou baixe `contexto.md`.
   Alterar o formulário exige atualizar a prévia antes de exportar.
   A regeneração pede confirmação se houver edições manuais.

Cada bloco aceita até 4.000 caracteres. A rota pública `POST /api/v1/context/preview`
recebe `objective`, opcionalmente `profile`, `inputs`, `constraints`, `output`,
`questions` e `skill` com slug, version e values. O servidor verifica a versão
pública e os parâmetros. Apenas as instruções do SKILL.md são incluídas,
sem importar anexos ou buscar links. A resposta é texto Markdown, sem persistência
ou chamadas de IA. As alterações manuais ficam no navegador até sair da página.
Não forneça credenciais nem inclua informações privadas no arquivo exportado.

## Minha biblioteca

Entre em [Minha conta](http://127.0.0.1:3000/login), abra uma skill no
[catálogo](http://127.0.0.1:3000/skills) e escolha **Adicionar aos favoritos**.
[Minha biblioteca](http://127.0.0.1:3000/library) mostra os favoritos mais
recentes primeiro. Você pode remover um item pela biblioteca ou pelos detalhes.

O favorito aponta para a skill e acompanha sua versão pública atual. Sem versão
pública, a skill fica oculta até uma nova publicação. Remover um favorito afeta
apenas sua conta.

### Cópias privadas

Após gerar a prévia no Builder de uma skill, validar o Markdown ou montar um
contexto com uma skill selecionada, abra **Salvar cópia privada**. Informe um
nome e confirme em **Salvar na biblioteca**. Apenas essa ação grava o conteúdo
e os parâmetros na conta autenticada. Não inclua credenciais ou dados sensíveis.
O exemplo independente do Builder e contextos sem skill não possuem versão
de origem e continuam temporários.

Em **Minha biblioteca**, abra uma cópia para mudar seu nome e conteúdo.
Os parâmetros registram as escolhas originais. O arquivo exportado contém o
texto salvo, sem anexos, em SKILL.md, prompt.txt ou contexto.md conforme a origem.
Uma nova publicação não atualiza as cópias. A revogação da versão original
bloqueia novos downloads, mantendo a consulta e a exclusão pelo proprietário.

Alterações e exclusões exigem a revisão atual. Em conflito, preserve o texto
digitado antes de reabrir a cópia para comparar as versões. A exclusão exige
confirmação e não afeta o catálogo nem os favoritos.

A API privada usa `/api/v1/me/skills` para listar e criar. Em `/{id}`, GET
consulta e PATCH recebe name, content e revision. DELETE exige a revisão
na query e `/{id}/export` entrega o arquivo. Acesso de outra conta retorna
404. Revisão desatualizada retorna 409.

A API exige sessão e determina o proprietário pelo cookie. As mutações usam
as mesmas proteções de origem e cabeçalhos descritas em [AUTH](docs/AUTH.md).

| Método e rota | Uso |
|---|---|
| GET /api/v1/me/favorites | Lista privada com limit, offset e filtro opcional skill_id |
| POST /api/v1/me/favorites | Envie o campo skill_id retornado pelo catálogo. Repetir não duplica o favorito. |
| DELETE /api/v1/me/favorites/{skill_id} | Remove apenas o vínculo com a conta autenticada. Retorna 204 mesmo se o vínculo não existir. |

## Painel editorial

Entre em [Minha conta](http://127.0.0.1:3000/login) e abra o
[painel editorial](http://127.0.0.1:3000/admin). Usuários comuns não recebem
acesso. Para provisionar uma conta já cadastrada, o operador autorizado executa
na raiz, em terminal local, e informa o e-mail verificado quando solicitado.

```sh
cd backend && uv run --env-file ../.env python -m app.modules.admin.provision editor
```

Os papéis aceitos são `editor`, `admin` e `user`. Trocar o papel encerra as sessões
e invalida a recuperação pendente da conta. A auditoria identifica a operação
como local, sem atribuí-la a uma sessão web.

1. O editor ou administrador cola o conteúdo de skillvault.json e SKILL.md
   em **Cadastrar skill ou nova versão**. O formulário atende pacotes sem anexos.
2. Salve o rascunho, confira os arquivos e solicite revisão. O par slug e versão
   é único. Para corrigir um pacote, cadastre outra versão.
3. O administrador verifica licença, autoria, exemplos, segurança e compatibilidade.
   Publicar substitui a versão pública da skill e arquiva a anterior.
4. Arquivar ou revogar a versão atual remove o acesso público e os downloads.
   Nenhuma versão anterior volta ao catálogo automaticamente.

O histórico exibe os últimos 100 eventos para administradores. O banco mantém
os arquivos da versão. O painel não modifica o Git nem sincroniza o registry.
A publicação inicial por terminal descrita abaixo é independente do painel.

## Library

Acesse [o catálogo](http://127.0.0.1:3000/skills) após aplicar as migrations.
O servidor Next.js usa API_URL internamente, com padrão local
`http://127.0.0.1:8000/api/v1`. O Compose usa a rede interna.
O catálogo começa vazio. Nenhum pacote é publicado automaticamente.
Para reproduzir a [publicação aprovada](docs/REVISAO_ORGANIZAR_NOTAS.md)
em um banco local migrado, com o Compose ativo, execute a partir da raiz

```sh
cd backend
uv run pytest -q tests/test_editorial.py
uv run --env-file ../.env python -m app.modules.catalog.publish organizar-notas
uv run python -m tests.check_local_release
```

Abra [Organizar notas 1.0.0](http://127.0.0.1:3000/skills/organizar-notas).
O comando manual confere versão e SHA-256 em `skill-registry/approved.json` e
grava categoria, tags, versão e arquivos em uma transação. Repetir a operação
mantém a publicação existente. O comando recusa substituir versões ou reativar
uma skill revogada. Alterações de conteúdo exigem nova revisão e versionamento.
A verificação HTTP usa a porta 3000 e pressupõe o catálogo inicial.

- `GET /api/v1/categories` lista categorias com versões públicas.
- `GET /api/v1/skills?q=notas&category=produtividade&type=instruction&limit=20&offset=0` combina busca e filtros. O filtro adicional `tag` aceita uma tag.
- `GET /api/v1/skills/{slug}` retorna a versão pública atual.
- `GET /api/v1/skills/{slug}/versions/{version}/export?format=zip` aceita também `prompt` e `markdown`. Pacotes com anexos exigem ZIP para preservar os arquivos ao baixar o Markdown.

O leitor de diretórios aceita SKILL.md e skillvault.json na raiz e arquivos
de texto .md, .txt e .json em references, examples e assets. A validação
técnica não substitui revisão de licença, segurança e conteúdo. Os testes
usam dados sintéticos em transação revertida ao final.

## Status e governança

A Fase 0 foi aceita, incluindo a execução do GitHub Actions confirmada pelo
responsável. O marco M1 da Fase 1 foi validado localmente. Autenticação e administração ficam
na Fase 2 conforme o [roadmap](docs/ROADMAP.md). Consulte o
[backlog](docs/BACKLOG.md) para evidências e pendências.
