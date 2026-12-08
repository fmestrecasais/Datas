"""
Calendário de Datas Temáticas: Fundação Mestre Casais

Lê as datas de datas.csv e gera:
    calendario/datas-tematicas.ics   calendário para subscrever (Outlook, iPhone, Google)
    listas/<ano>.md                  lista anual, com o dia da semana de cada data

O calendário inclui o ano anterior, o corrente e os dois seguintes, para que
quem o subscreve tenha sempre datas à frente. Só usa a biblioteca padrão do
Python (não há nada para instalar).

Executar:  python3 gerar.py            (anos à volta do ano corrente)
           python3 gerar.py 2027 2028  (só estes anos)

Antes de gerar, o script valida datas.csv. Se encontrar um problema (por
exemplo, um ";" a mais nas notas, uma regra mal escrita ou um id repetido),
mostra a linha e o motivo e termina com erro, sem alterar nenhum ficheiro.

Formato das regras na coluna "regra" de datas.csv:
    MM-DD                    data fixa, ex.: 06-05
    primeira-segunda:MM      primeira segunda-feira do mês, ex.: primeira-segunda:10
    ultimo-sabado:MM         último sábado do mês, ex.: ultimo-sabado:03
    intervalo:MM-DD:MM-DD    período de vários dias, ex.: intervalo:09-16:09-22
    pascoa                   domingo de Páscoa (calculado para cada ano)
"""

import calendar
import csv
import datetime
import os
import re
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
FICHEIRO_DATAS = os.path.join(PASTA, "datas.csv")
FICHEIRO_ICS = os.path.join(PASTA, "calendario", "datas-tematicas.ics")
PASTA_LISTAS = os.path.join(PASTA, "listas")

NOME_CALENDARIO = "FMC | Datas Temáticas"
# Prefixo do título de cada evento no calendário, para distinguir estas datas
# das restantes entradas da agenda. Deixar "" para não usar prefixo.
PREFIXO = "[FMC_DT] "

COLUNAS = ["id", "nome", "regra", "categoria", "entidade", "desde", "publicado", "fonte", "notas"]
OBRIGATORIAS = ["id", "nome", "regra", "categoria"]

DIAS_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


class ErroDados(ValueError):
    """Problema em datas.csv. A mensagem lista todas as linhas com erro."""


# ══════════════════════════════════════════════════════════════════════════════
#  REGRAS DE DATA
# ══════════════════════════════════════════════════════════════════════════════

def domingo_de_pascoa(ano):
    """Domingo de Páscoa (calendário gregoriano, algoritmo de Meeus/Jones/Butcher)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    dia_semana = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * dia_semana) // 451
    mes = (h + dia_semana - 7 * m + 114) // 31
    dia = ((h + dia_semana - 7 * m + 114) % 31) + 1
    return datetime.date(ano, mes, dia)


def _mes(texto):
    if not re.fullmatch(r"\d{2}", texto) or not 1 <= int(texto) <= 12:
        raise ValueError(f"mês inválido: '{texto}' (usar 01 a 12)")
    return int(texto)


def _dia_do_ano(texto, ano):
    """'MM-DD' -> data no ano indicado (erro claro se a data não existir)."""
    if not re.fullmatch(r"\d{2}-\d{2}", texto):
        raise ValueError(f"data inválida: '{texto}' (usar o formato MM-DD)")
    mes, dia = _mes(texto[:2]), int(texto[3:])
    try:
        return datetime.date(ano, mes, dia)
    except ValueError:
        raise ValueError(f"a data '{texto}' não existe em {ano}") from None


def calcular(regra, ano):
    """Devolve (início, fim) da data no ano indicado. Fim é igual ao início se for um só dia."""
    regra = regra.strip()
    if regra == "pascoa":
        d = domingo_de_pascoa(ano)
        return d, d
    if regra.startswith("primeira-segunda:"):
        mes = _mes(regra.split(":", 1)[1])
        dia = 1 + (7 - datetime.date(ano, mes, 1).weekday()) % 7
        d = datetime.date(ano, mes, dia)
        return d, d
    if regra.startswith("ultimo-sabado:"):
        mes = _mes(regra.split(":", 1)[1])
        ultimo = datetime.date(ano, mes, calendar.monthrange(ano, mes)[1])
        d = ultimo - datetime.timedelta(days=(ultimo.weekday() - 5) % 7)
        return d, d
    if regra.startswith("intervalo:"):
        partes = regra.split(":")
        if len(partes) != 3:
            raise ValueError(f"intervalo inválido: '{regra}' (usar intervalo:MM-DD:MM-DD)")
        inicio, fim = _dia_do_ano(partes[1], ano), _dia_do_ano(partes[2], ano)
        if fim < inicio:
            raise ValueError(f"intervalo invertido: '{regra}' (o fim é antes do início)")
        return inicio, fim
    d = _dia_do_ano(regra, ano)
    return d, d


# ══════════════════════════════════════════════════════════════════════════════
#  LEITURA E VALIDAÇÃO DE datas.csv
# ══════════════════════════════════════════════════════════════════════════════

def ler_datas(caminho=FICHEIRO_DATAS):
    """Lê e valida datas.csv. Levanta ErroDados com todos os problemas encontrados."""
    with open(caminho, encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f, delimiter=";")
        if leitor.fieldnames != COLUNAS:
            raise ErroDados(f"o cabeçalho de datas.csv tem de ser exatamente: {';'.join(COLUNAS)}")
        linhas = list(leitor)

    problemas, vistos = [], {}
    for n, linha in enumerate(linhas, start=2):  # a linha 1 é o cabeçalho
        if None in linha:
            problemas.append(f"linha {n}: há ';' a mais (nas notas, usar vírgulas ou pontos)")
            continue
        if any(v is None for v in linha.values()):
            problemas.append(f"linha {n}: faltam colunas (devem ser {len(COLUNAS)}, separadas por ';')")
            continue
        for coluna in OBRIGATORIAS:
            if not linha[coluna].strip():
                problemas.append(f"linha {n}: a coluna '{coluna}' está vazia")
        ident = linha["id"].strip()
        if ident and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ident):
            problemas.append(f"linha {n}: id '{ident}' inválido (só minúsculas, números e hífenes)")
        if ident in vistos:
            problemas.append(f"linha {n}: id '{ident}' repetido (já usado na linha {vistos[ident]})")
        vistos.setdefault(ident, n)
        desde = linha["desde"].strip()
        if desde and not re.fullmatch(r"\d{4}", desde):
            problemas.append(f"linha {n}: 'desde' deve ser um ano com 4 algarismos")
        fonte = linha["fonte"].strip()
        if fonte and not fonte.startswith("https://"):
            problemas.append(f"linha {n}: 'fonte' deve começar por https://")
        if linha["regra"].strip():
            for ano in (2024, 2025):  # um ano bissexto e um normal
                try:
                    calcular(linha["regra"], ano)
                except ValueError as e:
                    problemas.append(f"linha {n}: regra '{linha['regra']}': {e}")
                    break
    if problemas:
        raise ErroDados("problemas em datas.csv:\n  - " + "\n  - ".join(problemas))
    return linhas


def titulo(linha, ano):
    """Nos aniversários com ano de fundação, acrescenta o número: '6.º Aniversário da ...'."""
    desde = linha.get("desde", "").strip()
    if desde:
        return f"{ano - int(desde)}.º {linha['nome']}"
    return linha["nome"]


def eventos_do_ano(linhas, ano):
    eventos = []
    for linha in linhas:
        inicio, fim = calcular(linha["regra"], ano)
        eventos.append({**linha, "titulo": titulo(linha, ano), "inicio": inicio, "fim": fim})
    return sorted(eventos, key=lambda e: (e["inicio"], e["titulo"]))


# ══════════════════════════════════════════════════════════════════════════════
#  CALENDÁRIO (.ics)
# ══════════════════════════════════════════════════════════════════════════════

def _escapar(texto):
    return (texto.replace("\\", "\\\\").replace(";", "\\;")
                 .replace(",", "\\,").replace("\n", "\\n"))


def _dobrar(linha):
    """Linhas de no máximo 75 octetos, como pede a norma iCalendar (RFC 5545)."""
    if len(linha.encode("utf-8")) <= 75:
        return linha
    partes, atual = [], b""
    for ch in linha:
        b = ch.encode("utf-8")
        if len(atual) + len(b) > (75 if not partes else 74):
            partes.append(atual.decode("utf-8"))
            atual = b""
        atual += b
    partes.append(atual.decode("utf-8"))
    return "\r\n ".join(partes)


def conteudo_ics(linhas, anos, agora):
    """Texto completo do calendário. `agora` é o DTSTAMP (data e hora em UTC)."""
    dtstamp = agora.strftime("%Y%m%dT%H%M%SZ")
    saida = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Fundacao Mestre Casais//Datas Tematicas//PT",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{NOME_CALENDARIO}",
        "X-WR-CALDESC:Datas temáticas e institucionais da Fundação Mestre Casais",
        "X-WR-TIMEZONE:Europe/Lisbon",
        "REFRESH-INTERVAL;VALUE=DURATION:P1D",
        "X-PUBLISHED-TTL:P1D",
    ]
    for ano in anos:
        for e in eventos_do_ano(linhas, ano):
            descricao = []
            if e.get("entidade"):
                descricao.append(f"Entidade: {e['entidade']}")
            if e.get("publicado"):
                descricao.append(f"Assinalado pela FMC em: {e['publicado']}")
            if e.get("notas"):
                descricao.append(e["notas"])
            if e.get("fonte"):
                descricao.append(f"Fonte: {e['fonte']}")
            saida += [
                "BEGIN:VEVENT",
                f"UID:{e['id']}-{ano}@datas-tematicas.fmc",
                f"DTSTAMP:{dtstamp}",
                f"DTSTART;VALUE=DATE:{e['inicio']:%Y%m%d}",
                f"DTEND;VALUE=DATE:{e['fim'] + datetime.timedelta(days=1):%Y%m%d}",
                f"SUMMARY:{_escapar(PREFIXO + e['titulo'])}",
                f"DESCRIPTION:{_escapar(chr(10).join(descricao))}",
                f"CATEGORIES:{_escapar(e['categoria'])}",
                "TRANSP:TRANSPARENT",  # não aparece como "ocupado" na agenda
                "END:VEVENT",
            ]
    saida.append("END:VCALENDAR")
    return "\r\n".join(_dobrar(linha) for linha in saida) + "\r\n"


def _sem_dtstamp(texto):
    return "\n".join(linha for linha in texto.splitlines() if not linha.startswith("DTSTAMP:"))


def gerar_ics(linhas, anos, destino=FICHEIRO_ICS, agora=None):
    """
    Grava o calendário. Se nada mudou além do DTSTAMP, mantém o ficheiro como
    está, para não criar commits sem alterações reais. Devolve True se gravou.
    """
    agora = agora or datetime.datetime.now(datetime.UTC)
    novo = conteudo_ics(linhas, anos, agora)
    if os.path.exists(destino):
        with open(destino, encoding="utf-8", newline="") as f:
            if _sem_dtstamp(f.read()) == _sem_dtstamp(novo):
                return False
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="") as f:
        f.write(novo)
    return True


# ══════════════════════════════════════════════════════════════════════════════
#  LISTA ANUAL (.md)
# ══════════════════════════════════════════════════════════════════════════════

def _data_por_extenso(inicio, fim):
    if inicio == fim:
        return f"{inicio.day} de {MESES[inicio.month - 1]}"
    if inicio.month == fim.month:
        return f"{inicio.day} a {fim.day} de {MESES[fim.month - 1]}"
    return f"{inicio.day} de {MESES[inicio.month - 1]} a {fim.day} de {MESES[fim.month - 1]}"


def conteudo_lista(linhas, ano):
    eventos = eventos_do_ano(linhas, ano)
    md = [f"# Datas temáticas {ano}", "",
          f"Gerado automaticamente a partir de `datas.csv`. {len(eventos)} datas.", ""]
    mes_atual = None
    for e in eventos:
        if e["inicio"].month != mes_atual:
            mes_atual = e["inicio"].month
            if md[-1] != "":
                md.append("")
            md += [f"## {MESES[mes_atual - 1].capitalize()}", "",
                   "| Data | Dia | Data temática | Tema | Assinalado em |",
                   "|---|---|---|---|---|"]
        dia = DIAS_SEMANA[e["inicio"].weekday()]
        md.append(f"| {_data_por_extenso(e['inicio'], e['fim'])} | {dia} | {e['titulo']} "
                  f"| {e['categoria']} | {e.get('publicado', '')} |")
    return "\n".join(md) + "\n"


def gerar_lista(linhas, ano, pasta=PASTA_LISTAS):
    os.makedirs(pasta, exist_ok=True)
    with open(os.path.join(pasta, f"{ano}.md"), "w", encoding="utf-8") as f:
        f.write(conteudo_lista(linhas, ano))


# ══════════════════════════════════════════════════════════════════════════════

def anos_por_omissao(hoje=None):
    ano = (hoje or datetime.date.today()).year
    return [ano - 1, ano, ano + 1, ano + 2]


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    try:
        linhas = ler_datas()
    except ErroDados as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    try:
        anos = [int(a) for a in argumentos] if argumentos else anos_por_omissao()
    except ValueError:
        print("Erro: os argumentos têm de ser anos, ex.: python3 gerar.py 2027 2028", file=sys.stderr)
        return 1
    mudou = gerar_ics(linhas, anos)
    for ano in anos:
        gerar_lista(linhas, ano)
    print(f"{len(linhas)} datas | anos: {', '.join(map(str, anos))}")
    print(f"Calendário: {os.path.relpath(FICHEIRO_ICS, PASTA)} "
          f"({'atualizado' if mudou else 'sem alterações'})")
    print(f"Listas: {', '.join(f'listas/{a}.md' for a in anos)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
