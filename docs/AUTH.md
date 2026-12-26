# Acesso local · SV-011 · 26/12/2026

A revogação imediata no logout e na troca de senha motivou o uso de sessões
opacas em PostgreSQL em vez de JWT autossuficiente. O navegador recebe um cookie
HttpOnly, SameSite=Lax, de 8 horas. Secure é o padrão, com exceção explícita
para HTTP de desenvolvimento no Compose. Apenas o resumo SHA-256 do token
permanece no banco. Senhas usam Argon2id. O papel é consultado a cada acesso.
A escolha técnica fica registrada para revisão do responsável.

O Next.js encaminha as rotas abaixo para /api/v1 na API. Mutações exigem
JSON, origem local permitida e o cabeçalho X-SkillVault com valor 1.
Não há CORS aberto. Respostas privadas usam Cache-Control no-store.

| Método e rota | Entrada | Resultado |
|---|---|---|
| POST /auth/register | email, password (12 a 128 caracteres) | 202 genérico, sempre papel user no cadastro |
| POST /auth/login | email, password | 200 com email e role ou 401 |
| GET /users/me | cookie | 200 com email e role ou 401 |
| POST /auth/logout | {} | 204 e revogação |
| POST /auth/recovery | email | 202 genérico |
| POST /auth/reset | token, password | 204, invalida sessões e consome token ou 400 |

O operador local verifica a identidade por canal independente e emite o código
no terminal após a solicitação. Não há envio de e-mail. O código expira em
15 minutos. O limite de tentativas por conta é aplicado no PostgreSQL.
Papéis editor e admin são exclusivos de provisionamento controlado.
