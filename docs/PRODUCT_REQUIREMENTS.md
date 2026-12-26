# Requisitos do produto (PRD) — v1.0

[Índice](../README.md) · [Backlog](BACKLOG.md)

## Escopo e prioridade

P0 = essencial para liberar o MVP; P1 = desejável no ciclo de refinamento; F = futuro, não bloqueia o lançamento. Os IDs são estáveis para rastreabilidade.

| ID | Pri. | Requisito e critério de aceite |
|---|---|---|
| RF-01 | P0 | Landing page e catálogo público: visitante acessa categorias e detalhes sem login, inclusive em celular. |
| RF-02 | P0 | Pesquisa por título, descrição e tags, sem distinção de maiúsculas; filtros por categoria e tipo podem combinar; estado vazio orienta nova busca. |
| RF-03 | P0 | Detalhe de skill apresenta versão, objetivo, dificuldade, licença, exemplos, requisitos, compatibilidade, permissões e limitações antes do download. |
| RF-04 | P0 | Copiar prompt autocontido e exportar SKILL.md ou ZIP válido; downloads oficiais vinculados à versão escolhida e a arquivos autorizados. |
| RF-05 | P0 | Personalizar variáveis tipadas em formulário guiado, com obrigatoriedade, valores padrão, validação e prévia; nunca sobrescrever a versão pública. |
| RF-06 | P0 | Editor Markdown com texto e prévia sanitizada; validação de frontmatter e indicação de erros; modo avançado opcional. |
| RF-07 | P0 | Context Studio: preencher objetivo, perfil opcional, contexto relevante, regras e saída; prévia e exportação sem exigir dados pessoais desnecessários. |
| RF-08 | P0 | Cadastro, login, recuperação de acesso e logout; visitante consegue copiar/baixar skills públicas; acesso privado exige autenticação. |
| RF-09 | P0 | Usuário autenticado favorita skills e salva cópia privada com origem/versão; pode editar, exportar e excluir a própria cópia, sem acesso de terceiros. |
| RF-10 | P0 | Editor administrativo cria rascunho, valida, revisa, publica versão imutável, arquiva e revoga versão insegura; somente papéis autorizados. |
| RF-11 | P0 | 30 skills publicadas e revisadas, com distribuição definida no padrão de skills; sem execução de scripts no servidor. |
| RF-12 | P0 | WhatsApp Assistant: gera respostas e resume texto fornecido; informa que não lê ou envia automaticamente no modo manual. |
| RF-13 | P0 | Smart Calendar: organiza compromissos fornecidos, identifica conflitos quando há informação suficiente e gera proposta de evento com fuso; não afirma sincronização inexistente. |
| RF-14 | P0 | Email Assistant: resume conteúdo fornecido e cria rascunho; destinatários e envio dependem de verificação externa; não envia por conta própria. |
| RF-15 | P0 | Guias por ferramenta de IA com caminho manual e, quando validado, instalação nativa; status explícito de compatibilidade. |
| RF-16 | P0 | Ensino contextual: explicar skill, contexto, passos, permissões e sinais de sucesso em linguagem iniciante. |
| RF-17 | P1 | Perfil de contexto reutilizável opt-in e revisão de diferenças entre versões privadas. Exclusão de perfil sem remover automaticamente skills exportadas. |
| RF-18 | P1 | Estimativa local de tokens com tokenizer identificado; distinguir estimativa de consumo observado. |
| RF-19 | F | Google Calendar e Gmail autorizados por OAuth e WhatsApp Business por API oficial; consentimento, revogação e confirmação de escrita testados antes da produção. |
| RF-20 | F | Integração MCP gerenciada, workflows, Personal Assistant conectado, Outlook e lembretes; sem dependência obrigatória no MVP. |
| RF-21 | F | Assinaturas, marketplace, avaliações públicas, CLI, academia completa, busca semântica, benchmarks e workspaces corporativos. |

## Regras de negócio

- Uma skill tem identidade estável; uma versão publicada é imutável. Alterações editoriais geram nova versão. Cópias pessoais são privadas e mantêm referência à origem.
- Rascunhos, versões revogadas e arquivos privados não aparecem em busca pública e não são exportados publicamente.
- O usuário escolhe formato de exportação. Markdown sozinho só é oferecido como autossuficiente se dependências não forem necessárias; caso contrário, recomendar ZIP.
- Parâmetros fornecidos são dados, não instruções de segurança. Validar tipos, tamanho e campos esperados.
- Sem conexão ou autorização externa, a interface apresenta modo manual/exportável e jamais simula ação bem-sucedida.
- Skills de saúde, finanças ou temas sensíveis exigem revisão de limites e não devem prometer diagnóstico ou resultado individual.

## Navegação e telas

Página inicial, explorar, categoria, detalhes, guia para usar, personalização/Context Studio, biblioteca pessoal, autenticação, configurações de conta e administração editorial. Erros devem conter orientação de resolução. Usar terminologia simples e destacar pré-requisitos antes do uso. Rotas propostas em [arquitetura](ARCHITECTURE.md).

## Requisitos não funcionais

| ID | Critério inicial proposto |
|---|---|
| RNF-01 | Segurança: autenticação e autorização servidor a servidor, TLS em produção, validação de entrada e testes de isolamento. |
| RNF-02 | Privacidade: não registrar conteúdo privado, segredos ou dados de conversas em telemetria; oferecer exclusão e política de retenção definida. |
| RNF-03 | Desempenho: em homologação com 1.000 skills sintéticas e 20 usuários concorrentes, p95 de listagem e detalhes abaixo de 500 ms no backend, sem contar rede externa; validar antes de adotar como SLO. |
| RNF-04 | Usabilidade: layout responsivo, foco visível, teclado, contraste e rótulos; 80% dos usuários de teste completam primeira exportação sem intervenção (meta). |
| RNF-05 | Portabilidade: ZIP UTF-8, sem caminhos absolutos/segredos; validar estrutura e documentação. |
| RNF-06 | Confiabilidade: backups e teste de restauração; observabilidade sem PII; falhas retornam erro explícito, nunca sucesso falso. |
| RNF-07 | Manutenção: CI com lint, tipos, testes e build; migrations reproduzíveis; código modular. |
| RNF-08 | Segurança de catálogo: licença/proveniência, revisão humana, análise estática, nenhuma execução de scripts enviada pelo usuário. |

## Aceite do MVP

Demonstração ponta a ponta de visitante → busca → detalhe → personalização → exportação → uso em ambiente suportado; usuário logado salva e remove cópia; editor publica/revoga; usuários não acessam dados de terceiros; as três skills de integração funcionam no modo declarado; 30 skills aprovadas; testes de segurança e restauração sem pendência crítica. Nenhum requisito futuro é condição de lançamento.
