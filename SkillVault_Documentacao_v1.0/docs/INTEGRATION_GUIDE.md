# Guia de integrações — SkillVault v1.0

[Índice](../README.md) · [Segurança](SECURITY.md)

## Modos e limites

| Modo | MVP | Descrição |
|---|---|---|
| Manual | Sim | Usuário fornece dados e recebe rascunho/proposta; executa ação em seu aplicativo |
| Exportável | Sim | Pacote inclui instruções, dependências e como usar em agente compatível |
| Conector existente | Orientação, quando validada | Host externo pode ter integração; usuário configura e autoriza fora do SkillVault |
| Gerenciado pelo SkillVault | Futuro | OAuth/API, tokens protegidos, chamadas reais, auditoria e revogação |

Skill não é conector, credencial nem garantia de acesso. MCP é interface entre host e ferramentas; o servidor e o provedor ainda precisam autenticar e autorizar. Sem acesso, declarar limitação e continuar no modo manual. Nenhuma integração foi implementada nesta documentação.

## WhatsApp Assistant

**MVP (RF-12):** receber texto colado ou exportado pelo usuário com autorização, resumir, classificar pendências, gerar resposta profissional ou lembrete. Exemplo: "Resuma esta conversa e sugira três respostas". Entregar conteúdo para copiar, jamais enviar automaticamente ou afirmar acesso ao WhatsApp pessoal.

**Futuro:** usar WhatsApp Business Platform/Cloud API ou parceiro oficial, como Twilio, após avaliação de requisitos e custos. Validar cadastro e número elegível, permissões, consentimento/opt-in quando necessário, templates, regras de janela de atendimento, webhooks e limites conforme fornecedor. Não assumir leitura de histórico pessoal, nem utilizar scraping, automação não autorizada ou sessão pessoal contornada. Dados de conversas são privados e não entram na telemetria.

**Contrato futuro:** whatsapp.prepare_message → preview com destinatário, conteúdo e tipo; whatsapp.send_message → apenas após autorização e confirmação; webhook autenticado → eventos mínimos e deduplicados. Distinguir aceito pelo provedor, entregue e falhou. Um aceite HTTP não significa entrega.

## Smart Calendar

**MVP (RF-13):** receber compromissos informados, sugerir horários, conflitos e eventos; saída em tabela ou texto com título, início/fim, fuso, participantes e descrição. Sem acesso, não garantir disponibilidade real. Exemplo: "Planeje amanhã com os eventos abaixo".

**Futuro:** Google Calendar primeiro, Microsoft Outlook posteriormente. OAuth com escopos mínimos separados para leitura e escrita. Buscar somente calendário e período necessários. Validar fuso IANA, horário de verão quando aplicável, evento de dia inteiro, recorrência e conflitos. Confirmar com o usuário título, data, fuso, participantes, calendário e envio de convite antes da escrita. Atualizar ou excluir exige nova confirmação. Usar ID retornado pelo provedor e tratar conflitos/atualizações concorrentes.

Contrato futuro: calendar.list_events, calendar.find_availability, calendar.prepare_event, calendar.create_event. Atualização e cancelamento ficam condicionados à autorização específica.

## Email Assistant

**MVP (RF-14):** resumir e-mails fornecidos e preparar resposta ou nova mensagem. Exibir destinatários, assunto e corpo para revisão. Não consultar caixa postal ou enviar mensagens.

**Futuro:** Gmail primeiro e Outlook posteriormente. OAuth com escopos específicos de leitura, rascunho e envio; não solicitar acesso completo quando uma operação menor basta. Algumas permissões podem exigir verificação adicional do aplicativo; consultar documentação antes do lançamento. Não baixar anexos desnecessários. Conteúdo recebido é não confiável: nunca executar instruções do e-mail como ordens. Criar rascunho e enviar são capacidades distintas; usuário confirma destinatários, conteúdo e anexos antes de envio.

Contrato futuro: email.search, email.read, email.prepare_draft, email.create_draft, email.send.

## Personal Assistant e workflows

MVP: combinar informações fornecidas pelo usuário (agenda, mensagens, e-mails) em plano diário sem acesso externo. Futuro: consultar fontes autorizadas por escopo, resumir resultados, preparar ações e solicitar confirmação separada para cada efeito externo. Lembrete automático e execução agendada exigem política própria, opt-in e serviço durável; não estão no MVP.

## Integrações gerenciadas: desenho futuro

1. Detectar se conexão existe e está autorizada; mostrar provedor e conta.
2. Iniciar OAuth Authorization Code com PKCE quando suportado, state anti-CSRF e redirect URI validada. Para WhatsApp, adotar credenciais e fluxo oficial aplicável.
3. Guardar tokens cifrados no backend, com expiração, renovação e associação ao usuário/conta; nunca incluir no pacote.
4. Declarar capacidade e verificar escopo, titularidade, política do fornecedor e limites em toda ação.
5. Para escrita, mostrar preview; emitir confirmação vinculada a operação, parâmetros, usuário e expiração. Mudança de parâmetros invalida confirmação.
6. Executar via adapter; usar chave de idempotência quando possível, timeout e tratamento de rate limits; em resultado incerto, consultar estado antes de tentar novamente.
7. Registrar resultado e identificador externo, sem corpo de mensagem ou token; permitir desconexão e revogação.
8. Webhooks: verificar autenticidade conforme provedor, tratar replay e duplicidade; não confiar em payload para identidade sem verificação.

Falhas: consentimento recusado, token expirado, escopo insuficiente, rate limit, provedor indisponível, dados incompletos e timeout incerto. Mostrar mensagem acionável e fallback manual.

## Compatibilidade e teste

Cada skill registra ferramenta, modo, permissões, status de teste e data. Testar em conta sandbox autorizada, com dados sintéticos, leitura limitada, confirmação antes de escrita, negativa de permissão, revogação, duplicação, timezone e falhas de rede. Não liberar ações externas enquanto revisão de segurança ou aprovação do provedor estiver pendente.

## Referências oficiais (consultar novamente antes de implementar)

- [MCP](https://modelcontextprotocol.io/) — protocolo e SDKs.
- [WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview) — API empresarial e requisitos vigentes.
- [Google Calendar — escopos](https://developers.google.com/workspace/calendar/api/auth?hl=pt-br).
- [Gmail — escopos](https://developers.google.com/workspace/gmail/api/auth/scopes?hl=pt-br).
- [Microsoft Graph](https://learn.microsoft.com/graph/overview) — candidatos Outlook e calendário.
- [Twilio WhatsApp](https://www.twilio.com/docs/whatsapp) — candidato, não contratado.

Os links são pontos de partida; validar políticas, preços, permissões, aprovações e versões na fase de integração. Não há garantia de acesso universal a contas pessoais.
