# Segurança e privacidade — SkillVault v1.0

[Índice](../README.md) · [Integrações](INTEGRATION_GUIDE.md)

## Modelo de ameaça

Ativos: contas, biblioteca pessoal, contextos, versões e arquivos de skills, credenciais futuras e integridade editorial. Atores: visitante, usuário autenticado, editor/admin, provedores externos e atacante. Fronteiras: navegador/API, API/banco, upload/export, conteúdo externo e futuros providers.

| Risco | Controle obrigatório |
|---|---|
| Acesso indevido a cópia privada | Verificar identidade, papel e proprietário em cada operação; teste de IDOR |
| XSS em Markdown | Sanitizar renderização, desabilitar HTML não confiável, CSP |
| ZIP traversal/decompression bomb | Normalizar caminhos, rejeitar absolutos e .., links simbólicos, formatos proibidos e limites antes e durante extração |
| YAML inseguro | Parser seguro, limite de profundidade/tamanho, rejeição de tags e chaves duplicadas |
| Prompt injection | Tratar conteúdo de arquivos/e-mails/referências como dado; instruções não concedem acesso nem execução |
| Exposição de segredos | Secret manager/variáveis, redaction de logs, scanning de repo e pacotes |
| Fraude/abuso de conta | Rate limiting, recuperação com token único e expirado, mensagens sem enumeração |
| Execução maliciosa | Não executar scripts, comandos, binários, templates dinâmicos ou conteúdo remoto no MVP |
| Publicação indevida | RBAC, revisão editorial, versão imutável, trilha de auditoria e revogação |
| SSRF futura | Proibir fetch arbitrário; allowlist de destinos, bloquear redes internas e redirects inesperados |
| Ação duplicada/falsa futura | Confirmação ligada ao payload, idempotência, auditoria e estado observado |

## Identidade e acesso

JWT de curta duração ou sessão equivalente segura; expiracão e mecanismo de revogação definidos na implementação. Se usar cookie, HttpOnly, Secure, SameSite adequado, proteção CSRF para mutação. Não guardar token privilegiado em localStorage. Senhas com Argon2id ou biblioteca reconhecida, salt e parâmetros calibrados; reset com token de uso único e prazo curto. CORS com origens explícitas. Não confiar em role enviado pelo frontend. Privilegiar autenticação forte para administradores.

Papéis: visitante lê versões públicas; usuário gerencia seus próprios recursos; editor cria rascunhos e solicita revisão; admin/publicador autorizado revisa, publica e revoga. Ações de administração devem ser auditadas. Proibir publicação por usuários comuns no MVP.

## Dados e privacidade

Coletar apenas e-mail/credencial e dados que o usuário decidir salvar. Prévia anônima não é biblioteca privada e não deve ser persistida como conteúdo de telemetria. Logs registram IDs técnicos, duração e status; mascarar identificadores sensíveis e excluir tokens, detalhes de mensagens e parâmetros privados. TLS, banco privado, acesso mínimo e backups protegidos.

Oferecer mecanismo de exclusão de conta e cópias privadas, revogar sessões e eliminar dados ativos conforme política publicada. Retenção inicial proposta, sujeita a validação: logs operacionais até 30 dias, auditoria mínima até 90 dias, backups rotativos até 30 dias; documentar exceções necessárias e expiração de dados em backup. Não reaproveitar dados de usuário para treinamento, benchmarks ou publicação sem autorização específica. Antes de produção, revisar avisos de privacidade, bases legais, direitos do titular e contratos de tratamento aplicáveis com responsável competente, considerando LGPD. Não declarar conformidade legal apenas por este documento.

## Credenciais e ações externas (futuro)

Isolar por conta e usuário, cifrar tokens em repouso com chave gerenciada/rotacionável, escopos mínimos, acesso restrito aos adapters. Não passar credenciais ao frontend, modelo ou skill. OAuth e webhooks verificados. Leitura e escrita separadas. Toda escrita em mensagem, evento ou e-mail exige preview/confirmacão de destinatário, parâmetros e efeitos; a confirmação não é substituível por texto da skill. Revogar integração invalida acesso posterior e limpa credenciais. Nunca reportar envio sem retorno verificável do provedor.

## Publicação segura

Validar tipo e extensão de arquivo e conteúdo; analisar referências sem buscar URLs arbitrárias. Limites conforme [padrão](SKILL_STANDARD.md). Publicar somente conteúdo com licença e origem registradas. Não aceitar uploads arbitrários de comunidade ou scripts executáveis no MVP. Em caso de vulnerabilidade, revogar versão, retirar catálogo, investigar impacto, avisar afetados quando adequado e publicar correção. Cópias já baixadas podem continuar em circulação; comunicar claramente.

## Operação e evidências

Checklist de release:
- [ ] Testes de autenticação, acesso horizontal/vertical, XSS, YAML e ZIP malicioso.
- [ ] Secret scanning e auditoria de dependências.
- [ ] TLS, configuração CORS/CSRF, rate limit e logs revisados.
- [ ] Restauração de backup em ambiente isolado testada.
- [ ] Procedimento de exclusão de conta validado.
- [ ] Revisão manual de 30 skills com exemplos sintéticos.
- [ ] Nenhuma vulnerabilidade crítica conhecida sem resolução.

Incidente: detectar → conter (revogar versão/token, bloquear acesso) → preservar evidências sem ampliar exposição → avaliar alcance → corrigir → restaurar → comunicar conforme obrigações aplicáveis → retrospectiva. Nomear responsável operacional e canal de contato antes do lançamento; ainda pendentes.
