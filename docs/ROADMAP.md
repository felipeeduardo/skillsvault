# Roadmap — SkillVault v1.0

[Índice](../README.md) · [Backlog](BACKLOG.md)

## Estratégia

Trabalhar em fatias verticais e validar o uso antes de ampliar tecnologia. Prazos são estimativas para desenvolvimento paralelo à atividade profissional, não compromissos. Cada fase tem saída verificável. Não paralelizar entrega de integrações com arquitetura ainda instável.

| Fase | Horizonte indicativo | Entregas | Gate |
|---|---|---|---|
| 0 — Fundação | Semana 1 | Repositório, docs, decisões, ambiente local e CI | Ambiente reproduzível; backlog aceito |
| 1 — Library | Semanas 2–3 | Catálogo, busca, detalhes, versões e exportação | Usuário exporta skill aprovada |
| 2 — Context Engineering | Semanas 4–5 | Auth, administração editorial, favoritos, biblioteca privada, Builder/Studio, guias e 30 skills | Fluxo ponta a ponta e aceite P0 |
| 3 — Skill Connect | Após liberar MVP; semanas 6–8 como hipótese | Spikes de Calendar, Gmail e WhatsApp; protótipos com conta de teste | Consentimento, limites, confirmação e testes aprovados |
| 4 — Crescimento | Após evidência de demanda | 100+ skills, perfil reutilizável, tokens, assinatura, academy | Valor recorrente e viabilidade de custo |
| 5 — Ecossistema | Condicional | 500–1.000+ skills, CLI, marketplace, corporativo | Qualidade editorial e demanda comprovadas |

A fase 3 não bloqueia o MVP: as três skills prioritárias já estão disponíveis em modo manual/exportável na fase 2. A inclusão de conectores depende de aprovação de provedores e testes, e não deve ser tratada como prazo garantido.

## Decisão de sequência — 26/12/2026

SV-006 depende do controle de acesso de SV-011. O responsável optou por
manter os dois itens na Fase 2. A alternativa era antecipar autenticação para
a Fase 1. A Library terá apenas leitura e exportação públicas. Dados sintéticos
permitem testar o fluxo, mas o marco M1 exige revisão e aprovação de conteúdo.

## Marcos

M0: documentação aprovada. M1: primeira skill publicada e exportada do catálogo. M2: primeiro usuário personaliza e salva uma skill. M3: MVP com 30 skills e testes de aceite. M4: piloto com usuários iniciantes e análise de feedback. M5: primeira integração real em ambiente autorizado, idealmente agenda de leitura antes de escrita. M6: nova versão orientada por dados.

## Estratégia de expansão editorial

30 na primeira entrega; 100 após ampliar revisão; 200–500 conforme demanda e capacidade de manutenção; horizonte de 1.000+ sem data garantida. Pipeline: selecionar necessidade → identificar duplicação → escrever → estruturar → validar → testar → revisar → publicar → acompanhar feedback. Medir taxa de falha e manutenção de versões antigas. Não preencher catálogo com milhares de variantes de baixo valor.

## Critérios para avançar

- Fase 0: responsável aceita prioridades e decisões pendentes.
- MVP: testes críticos, aceite de usabilidade, segurança, backups e documentação concluídos.
- Integrações: acesso autorizado, custos e requisitos validados, fallback, revisão de segurança, revogação.
- Monetização: entrevistas e retenção indicam valor recorrente; precificação em aberto.
- Escala: somente mudar infra com métricas, gargalo e benefício demonstrados.

## Riscos e dependências

Aprovação de domínio/marca a cargo do responsável; aprovação de APIs externas pode atrasar; compatibilidade dos hosts pode variar; produção de skills exige revisão humana; dados pessoais exigem minimização. Reduzir dependências com export manual, usar dados sintéticos e evitar custos fixos de LLM no MVP.
