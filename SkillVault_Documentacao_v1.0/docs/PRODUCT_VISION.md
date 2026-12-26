# Visão do produto — SkillVault v1.0

[Índice](../README.md) · [Requisitos](PRODUCT_REQUIREMENTS.md)

## Problema

Quem entra na área de IA normalmente não sabe estruturar instruções, escolher referências, definir limites, fornecer dados relevantes ou avaliar respostas. Repete contexto em cada conversa, utiliza prompts genéricos e enfrenta documentação técnica fragmentada. Profissionais experientes também perdem tempo repetindo processos e adaptando instruções entre ferramentas.

## Proposta de valor

SkillVault reúne habilidades reutilizáveis e portáveis, com contexto organizado e orientação de uso. O usuário começa pelo problema a resolver, não pela tecnologia. Ele aprende durante o fluxo e pode evoluir de copiar um prompt até adaptar um pacote Agent Skills e conectar ferramentas autorizadas.

**Posicionamento:** biblioteca de habilidades de IA com engenharia de contexto para quem deseja resultados melhores sem precisar dominar IA desde o início.

## Pessoas e casos de uso

| Persona | Necessidade | Resultado desejado |
|---|---|---|
| Iniciante | Organizar agenda, escrever e-mail, responder WhatsApp | Instruções claras e conteúdo pronto para usar |
| Profissional | Reutilizar relatórios, rotinas, análise de arquivos | Padrões consistentes e menos retrabalho |
| Desenvolvedor | Criar skills, revisar código, estruturar contexto | Exportar, versionar e adaptar |
| Editor interno | Manter catálogo confiável | Publicar versões testadas e documentadas |

Mercado inicial: Brasil, linguagem pt-BR. Preparar textos e metadados para tradução; versão internacional após validação. O modelo freemium é hipótese comercial, não escopo técnico obrigatório do MVP.

## Pilares

1. **Skill Library**: catálogo pesquisável, curadoria, exemplos e downloads.
2. **Skill Builder**: personalização por parâmetros e edição avançada.
3. **Context Studio**: perfil, objetivo, referências relevantes, restrições e formato de saída.
4. **Skill Connect**: instruções e dependências de ferramentas externas; conexão gerenciada depois.
5. **Skill Academy**: educação contextual embutida no MVP; trilhas completas futuras.

## Jornada principal

Descobrir pelo objetivo → selecionar uma skill → conhecer benefícios e limites → preencher contexto → conferir prévia → escolher ferramenta → copiar prompt ou exportar pacote → seguir instruções → reutilizar/editar na biblioteca pessoal.

A jornada deve funcionar sem criar uma conta até o momento de salvar trabalho pessoal. Conexão externa não é pré-requisito para explorar catálogo.

## Estratégia de catálogo

Meta de lançamento: 30 skills revisadas; meta de expansão: 100, 500 e 1.000+, condicionadas à demanda e à capacidade editorial. Categorias são dados, não módulos de código. Evitar duplicação superficial: variantes de linguagem ou perfil devem usar parâmetros quando a finalidade é equivalente.

Diferenciais sustentáveis: documentação simples, licenciamento claro, compatibilidade verificada, personalização, evidências de qualidade e contexto mínimo suficiente. Não competir apenas por volume.

## Hipóteses e métricas

| Hipótese | Indicador | Sinal pretendido |
|---|---|---|
| A busca resolve necessidades reais | busca com clique em skill / buscas | crescimento |
| O fluxo é compreensível | primeira exportação / visitantes que abriram skill | crescimento |
| A personalização gera valor | exportações personalizadas / exportações | crescimento |
| Há utilidade recorrente | usuários que exportam novamente em 30 dias / coorte inicial | crescimento |
| Catálogo é confiável | skills aprovadas / skills revisadas; relatos de erro | qualidade alta, falhas baixas |

Proposta de teste: 10 a 15 usuários iniciantes, 3 tarefas guiadas (mensagem, agenda, documento), observando conclusão sem ajuda, tempo, dúvidas e percepção de utilidade. Meta inicial sugerida: 80% de conclusão sem intervenção. Medir apenas eventos necessários, sem gravar conteúdo privado. Não confundir download com execução bem-sucedida.

## Não objetivos

Não ser chatbot generalista, centralizar dados pessoais de usuários, executar código desconhecido, clonar ferramentas de IA ou prometer integração universal. Não garantir economia de tokens sem medição. Marketplace, monetização, automação multicanal e governança corporativa dependem de validação.
