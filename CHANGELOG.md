# Histórico de alterações

Registo das alterações relevantes ao projeto, da mais recente para a mais antiga. As atualizações automáticas do calendário não constam aqui (ver o histórico de commits).

## 2026-12-08: propostas do Dependabot só como aviso

- As propostas do Dependabot levam a etiqueta "não fazer merge" e aplicam-se num commit próprio, para o `dependabot[bot]` não constar dos contribuidores (ver "Manutenção" no README).
- O Dependabot passa a vigiar só as ações do GitHub; o ruff fica numa versão fixa (0.17.6).

## 2026-12-08: qualidade e verificação

- **Correção:** a nota do Ano Novo tinha um `;`, que é o separador do `datas.csv`, e a parte final da nota perdia-se no calendário. Corrigida.
- **Validação do `datas.csv`:** antes de gerar, o script verifica colunas, ids únicos, regras e ligações. Se houver um erro, a geração pára sem alterar nada e a Issue de falha indica a linha e o motivo.
- **Sem commits vazios:** se nada mudou além da data de geração, o calendário não é regravado.
- **Testes automáticos** (`testes/`) e workflow **Testes** em cada Pull Request e em cada alteração ao `main`, com verificação do código pelo ruff.
- **Segurança dos workflows:** ações fixadas por *commit* (SHA), permissões mínimas por job e limite de tempo de execução.
- **Agendamento sempre ativo:** num repositório público, o GitHub suspende os agendamentos ao fim de 60 dias sem atividade. A execução mensal passa a pedir ao GitHub para manter o workflow ativo.
- **Organização:** modelo de Pull Request com lista de verificação, `.gitattributes` para manter o formato do calendário, Dependabot também para o verificador de código, README com tarefas frequentes, resolução de problemas e secção de segurança.

## 2026-12-08: boas práticas

- Aviso de falha em Issue (etiqueta `falha-automatica`), fechado automaticamente quando a geração volta a funcionar.
- Dependabot para as ações do GitHub.

## 2026-12-08: direitos reservados

- Acrescentado o ficheiro `LICENSE` e a secção "Direitos" no README: todos os direitos reservados à Fundação Mestre Casais; o repositório é público apenas para permitir a subscrição do calendário.

## 2026-12-08: prefixo nos títulos

- Os eventos do calendário passam a ter o prefixo `[FMC_DT]` (FMC, Datas Temáticas) no título, para se distinguirem das restantes entradas da agenda. Configurável na variável `PREFIXO` de `gerar.py`.

## 2026-12-08: criação do projeto

- Lista inicial de 12 datas em `datas.csv`, levantadas a partir das publicações da FMC no Facebook, no Instagram e no LinkedIn em 2024, 2025 e 2026. A coluna `publicado` regista os anos em que cada data foi assinalada.
- `gerar.py` gera o calendário para subscrever (`calendario/datas-tematicas.ics`) e uma lista por ano (`listas/`), para o ano anterior, o corrente e os dois seguintes.
- Regras de data: fixa, primeira segunda-feira do mês, último sábado do mês, intervalo de dias e Páscoa.
- Workflow do GitHub Actions: gera tudo quando `datas.csv` muda e no dia 1 de cada mês.
