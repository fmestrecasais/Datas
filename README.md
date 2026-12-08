# 📅 FMC Datas Temáticas

Calendário das datas temáticas e institucionais que a Fundação Mestre Casais assinala nas redes sociais: dias internacionais ligados à sustentabilidade, aniversários e evocações da própria Fundação e mensagens de época.

Serve para planear publicações com antecedência. Há duas formas de o usar:

- **Calendário subscrito:** aparece no Outlook, no iPhone ou no Google Calendar ao lado da tua agenda e atualiza-se sozinho.
- **Lista anual:** uma tabela por ano em [`listas/`](listas), com o dia da semana de cada data.

O histórico de alterações está em [`CHANGELOG.md`](CHANGELOG.md).

---

## Subscrever o calendário

Endereço do calendário:

```
https://raw.githubusercontent.com/fmestrecasais/Datas/main/calendario/datas-tematicas.ics
```

| Aplicação | Como subscrever |
|---|---|
| **Outlook** | Calendário → **Adicionar calendário** → **Subscrever a partir da Web** → colar o endereço → dar o nome "FMC Datas Temáticas" |
| **iPhone / iPad** | Definições → Calendário → Contas → Adicionar conta → Outra → **Adicionar calendário subscrito** → colar o endereço |
| **Mac (Calendário)** | Ficheiro → **Nova subscrição de calendário** → colar o endereço |
| **Google Calendar** | Outros calendários → **+** → **A partir do URL** → colar o endereço |

As datas aparecem como eventos de dia inteiro, com o prefixo `[FMC_DT]` no título (ex.: "[FMC_DT] Dia Mundial do Ambiente"), sem alarme e sem marcar a agenda como ocupada. O prefixo pode ser mudado na variável `PREFIXO` de `gerar.py`. A descrição de cada evento indica a entidade que a instituiu e, quando existe, a fonte.

As aplicações vão buscar as alterações sozinhas, mas cada uma tem o seu ritmo: o Outlook e o Google podem demorar até um dia a mostrar uma data nova.

## Como funciona

```
 datas.csv (a lista de datas e as regras de cada uma)
          │
          ▼
 gerar.py calcula as datas do ano anterior, do corrente e dos dois seguintes
          │
          ▼
 calendario/datas-tematicas.ics  +  listas/<ano>.md
          │
          ▼
 o GitHub Actions faz isto sempre que datas.csv muda
 e no dia 1 de cada mês, e guarda o resultado no repositório
```

Não é preciso instalar nada: o script só usa o Python padrão.

## Estrutura do repositório

| Ficheiro | Para quê |
|---|---|
| `datas.csv` | **A lista de datas.** É o único ficheiro que se edita à mão |
| `gerar.py` | Gera o calendário e as listas a partir de `datas.csv` |
| `calendario/datas-tematicas.ics` | O calendário para subscrever (gerado, não editar) |
| `listas/<ano>.md` | A lista de cada ano (gerada, não editar) |
| `.github/workflows/gerar-calendario.yml` | Execução automática |
| `CHANGELOG.md` | Histórico das alterações |

## Acrescentar, alterar ou retirar uma data

Edita `datas.csv` diretamente no GitHub (ícone do lápis) e faz commit. O calendário e as listas são atualizados automaticamente em cerca de um minuto.

Cada linha tem estas colunas, separadas por `;`:

| Coluna | O que é | Exemplo |
|---|---|---|
| `id` | Identificador único, sem espaços. **Não alterar depois de criado**: é o que liga o evento nos calendários já subscritos | `environment` |
| `nome` | Nome da data, como aparece no calendário | `Dia Mundial do Ambiente` |
| `regra` | Quando acontece (ver abaixo) | `06-05` |
| `categoria` | Tema, para filtrar e organizar | `Ambiente e Biodiversidade` |
| `entidade` | Quem a instituiu (vazio nas mensagens de época) | `ONU` |
| `publicado` | Anos em que a FMC assinalou a data (histórico) | `2024, 2025, 2026` |
| `desde` | Só para aniversários: ano de fundação. O título passa a incluir o número (ex.: "6.º Aniversário da Fundação Mestre Casais") | `2021` |
| `fonte` | Ligação para a fonte oficial (opcional) | `https://...` |
| `notas` | Informação extra que aparece na descrição do evento (opcional) | `Confirmar a data` |

### Regras de data

| Regra | Significado | Exemplo |
|---|---|---|
| `MM-DD` | Data fixa | `06-05` (5 de junho) |
| `primeira-segunda:MM` | Primeira segunda-feira do mês | `primeira-segunda:10` (ex.: Dia Mundial do Habitat) |
| `ultimo-sabado:MM` | Último sábado do mês | `ultimo-sabado:03` (ex.: Hora do Planeta) |
| `intervalo:MM-DD:MM-DD` | Período de vários dias | `intervalo:09-16:09-22` (Semana Europeia da Mobilidade) |
| `pascoa` | Domingo de Páscoa, calculado para cada ano | `pascoa` |

Se precisares de uma regra nova (por exemplo, "segunda quinta-feira de novembro"), acrescenta-a à função `calcular()` em `gerar.py` e documenta-a nesta tabela.

## Manutenção

- **Avisos de falha:** se a geração falhar, o workflow abre uma Issue "Falha na atualização automática" (etiqueta `falha-automatica`), fechada automaticamente quando volta a funcionar. Quem acompanha o repositório (botão **Watch**) recebe a notificação.
- **Dependências:** o script não usa bibliotecas externas. O Dependabot propõe uma vez por mês as atualizações das ações do GitHub.
- **Proteção do `main`:** o ramo deve estar protegido contra *force push* e contra eliminação (Settings → Rules → Rulesets).

## Critérios de seleção

A lista parte do que a Fundação efetivamente publicou: são as datas assinaladas nas redes sociais da FMC (Facebook, Instagram e LinkedIn) em 2024, 2025 e 2026, levantadas em dezembro de 2026. A coluna `publicado` regista em que anos cada uma foi assinalada.

Para acrescentar uma data nova, basta juntar a linha a `datas.csv`. Nos dias internacionais da ONU, convém confirmar o nome e a data na [lista oficial](https://www.un.org/en/observances/list-days-weeks).

## Limitações conhecidas

- **Páscoa:** o calendário marca o domingo de Páscoa. Em 2025, a mensagem foi publicada na Sexta-feira Santa.
- **Ano Novo:** a mensagem tem sido publicada a 31 de dezembro ou a 1 de janeiro. O calendário marca 1 de janeiro.
- **Subscrição pública:** para as aplicações de calendário conseguirem ler o ficheiro sem palavra-passe, o repositório tem de ser público. O conteúdo é apenas uma lista de datas.

## Créditos

Desenvolvido pela Fundação Mestre Casais, com apoio de ferramentas de IA.

## Direitos

© 2026 Fundação Mestre Casais. Todos os direitos reservados (ver [`LICENSE`](LICENSE)). O repositório é público apenas para permitir a subscrição do calendário. A utilização, cópia ou redistribuição do código e dos dados depende de autorização prévia da Fundação.
