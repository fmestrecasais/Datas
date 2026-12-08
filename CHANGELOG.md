# Histórico de alterações

Registo das alterações relevantes ao projeto, da mais recente para a mais antiga. As atualizações automáticas do calendário não constam aqui (ver o histórico de commits).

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
