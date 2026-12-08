# 📅 FMC Datas Temáticas

![Gerar calendário](https://github.com/fmestrecasais/Datas/actions/workflows/gerar-calendario.yml/badge.svg) ![Testes](https://github.com/fmestrecasais/Datas/actions/workflows/testes.yml/badge.svg)

Calendário das datas temáticas e institucionais que a Fundação Mestre Casais assinala nas redes sociais: dias internacionais ligados à sustentabilidade, aniversários e evocações da própria Fundação e mensagens de época.

Serve para planear publicações com antecedência. Há duas formas de o usar:

- **Calendário subscrito:** aparece no Outlook, no iPhone ou no Google Calendar ao lado da tua agenda e atualiza-se sozinho.
- **Lista anual:** uma tabela por ano em [`listas/`](listas), com o dia da semana de cada data.

O histórico de alterações está em [`CHANGELOG.md`](CHANGELOG.md).

## Tarefas frequentes

| Quero... | Como |
|---|---|
| Ver as datas na minha agenda | [Subscrever o calendário](#subscrever-o-calendário) (uma vez só) |
| Ver a lista de um ano | Abrir [`listas/`](listas) e escolher o ano |
| Acrescentar, mudar ou retirar uma data | Editar [`datas.csv`](datas.csv) no GitHub ([como](#acrescentar-alterar-ou-retirar-uma-data)) |
| Saber se a última atualização correu bem | Ver o selo "Gerar calendário" no topo desta página (verde = tudo bem) |
| Perceber um aviso de falha | Abrir a Issue "Falha na atualização automática" ([o que fazer](#quando-algo-falha)) |
| Tratar uma proposta do Dependabot | [Manutenção](#manutenção): aplicar num commit próprio, **sem merge** |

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

Antes de gerar, `gerar.py` valida o `datas.csv`. Se houver um erro, a geração pára e nenhum ficheiro muda. Se nada mudou desde a última vez, o calendário não é regravado, para não haver commits sem alterações reais.

Não é preciso instalar nada: o script só usa o Python padrão.

## Estrutura do repositório

| Ficheiro | Para quê |
|---|---|
| `datas.csv` | **A lista de datas.** É o único ficheiro que se edita à mão |
| `gerar.py` | Gera o calendário e as listas a partir de `datas.csv` |
| `calendario/datas-tematicas.ics` | O calendário para subscrever (gerado, não editar) |
| `listas/<ano>.md` | A lista de cada ano (gerada, não editar) |
| `testes/` | Testes automáticos do gerador e do `datas.csv` |
| `.github/workflows/gerar-calendario.yml` | Geração automática do calendário |
| `.github/workflows/testes.yml` | Verificação automática em cada Pull Request e em cada alteração ao `main` |
| `.github/dependabot.yml` | Avisos mensais de versões novas das ações (etiqueta "não fazer merge") |
| `.github/pull_request_template.md` | Lista de verificação que aparece em cada Pull Request |
| `ruff.toml`, `requirements-dev.txt` | Configuração e versão do verificador de código |
| `.gitattributes` | Mantém as quebras de linha exigidas pelo formato do calendário |
| `CHANGELOG.md` | Histórico das alterações |
| `LICENSE` | Direitos reservados |

## Acrescentar, alterar ou retirar uma data

Edita `datas.csv` diretamente no GitHub (ícone do lápis) e faz commit. O calendário e as listas são atualizados automaticamente em cerca de um minuto.

Cada linha tem estas colunas, separadas por `;`. Por isso, **não uses `;` dentro dos textos** (nas notas, usa vírgulas ou pontos).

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

## Quando algo falha

Se a geração falhar, o workflow abre uma Issue "Falha na atualização automática" (etiqueta `falha-automatica`) com o motivo, por exemplo:

```
linha 5: há ';' a mais (nas notas, usar vírgulas ou pontos)
linha 9: regra '02-30': a data '02-30' não existe em 2024
```

Basta corrigir a linha indicada no `datas.csv`. A Issue fecha-se sozinha na execução seguinte que correr sem erros. Enquanto isso, o calendário publicado mantém-se como estava. Quem acompanha o repositório (botão **Watch**) recebe a notificação.

## Testes e verificação

Em cada Pull Request e em cada alteração ao `main`, o workflow **Testes** verifica:

- o código, com o [ruff](https://docs.astral.sh/ruff/) (erros comuns e estilo);
- o `datas.csv` (colunas, ids únicos, regras válidas, ligações em `https://`);
- as regras de data (Páscoa, primeira segunda-feira, último sábado, intervalos), o formato do calendário (linhas até 75 octetos, quebras de linha CRLF, um evento por data e por ano) e as listas anuais.

Um X vermelho no Pull Request indica que algo tem de ser corrigido antes do merge. Para correr os testes no teu computador:

```
pip install -r requirements-dev.txt
ruff check .
python3 -m unittest discover -s testes -v
```

## Manutenção

- **Dependências:** o gerador não usa bibliotecas externas, e o verificador de código (`ruff`, em `requirements-dev.txt`) fica numa versão fixa, para os testes não mudarem de um dia para o outro. Uma vez por mês, o Dependabot verifica se há versões novas das ações do GitHub. Quando há, abre um Pull Request com a etiqueta **não fazer merge**: o merge poria o `dependabot[bot]` na lista de contribuidores. Em vez disso, aplica-se a mesma alteração num commit próprio, num ramo à parte, com um Pull Request (o ficheiro pode ser editado no próprio GitHub, escolhendo "Create a new branch" ao gravar). Quando os testes passarem, faz-se merge; o Dependabot fecha a sua proposta sozinho.
- **Alterações ao código** (`gerar.py`, workflows): fazer num ramo à parte e abrir um Pull Request, para os testes correrem antes do merge. O modelo do Pull Request inclui uma lista de verificação.
- **Revisão anual:** em dezembro, confirmar no histórico de publicações da FMC se há datas novas a acrescentar ou datas a retirar.
- **Agendamento ativo:** num repositório público, o GitHub suspende os agendamentos ao fim de 60 dias sem atividade. Por isso, a execução mensal pede ao GitHub para manter o workflow ativo. Se, mesmo assim, aparecer no separador **Actions** o aviso "This scheduled workflow is disabled", basta abrir o workflow **Gerar calendário** e carregar em **Enable workflow**. Há margem: o calendário publicado cobre sempre os dois anos seguintes.

## Segurança

- O `main` está protegido contra *force push* e contra eliminação (Settings → Rules → Rulesets).
- As ações do GitHub estão fixadas por *commit* (SHA), com a versão em comentário, para não mudarem sem uma proposta revista. O Dependabot avisa quando há versões novas (ver "Manutenção").
- Cada workflow tem só as permissões de que precisa: os testes só leem o repositório; a geração pode gravar o calendário e abrir o aviso de falha; o passo mensal que mantém o agendamento ativo só pode gerir os workflows.
- Não há credenciais neste repositório.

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
