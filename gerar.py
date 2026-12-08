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
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
FICHEIRO_DATAS = os.path.join(PASTA, "datas.csv")
FICHEIRO_ICS = os.path.join(PASTA, "calendario", "datas-tematicas.ics")
PASTA_LISTAS = os.path.join(PASTA, "listas")

NOME_CALENDARIO = "FMC | Datas Temáticas"
# Prefixo do título de cada evento no calendário, para distinguir estas datas
# das restantes entradas da agenda. Deixar "" para não usar prefixo.
PREFIXO = "[FMC_DT] "
DIAS_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
               "sexta-feira", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


# ══════════════════════════════════════════════════════════════════════════════
#  DATAS
# ══════════════════════════════════════════════════════════════════════════════

def ler_datas():
    with open(FICHEIRO_DATAS, encoding="utf-8") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    ids = [l["id"] for l in linhas]
    repetidos = {i for i in ids if ids.count(i) > 1}
    if repetidos:
        raise ValueError(f"ids repetidos em datas.csv: {sorted(repetidos)}")
    return linhas


def domingo_de_pascoa(ano):
    """Domingo de Páscoa (calendário gregoriano, algoritmo de Meeus/Jones/Butcher)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return datetime.date(ano, mes, dia)


def calcular(regra, ano):
    """Devolve (início, fim) da data no ano indicado. Fim é igual ao início se for um só dia."""
    regra = regra.strip()
    if regra == "pascoa":
        d = domingo_de_pascoa(ano)
        return d, d
    if regra.startswith("primeira-segunda:"):
        mes = int(regra.split(":")[1])
        dia = 1 + (7 - datetime.date(ano, mes, 1).weekday()) % 7
        d = datetime.date(ano, mes, dia)
        return d, d
    if regra.startswith("ultimo-sabado:"):
        mes = int(regra.split(":")[1])
        ultimo = datetime.date(ano, mes, calendar.monthrange(ano, mes)[1])
        d = ultimo - datetime.timedelta(days=(ultimo.weekday() - 5) % 7)
        return d, d
    if regra.startswith("intervalo:"):
        _, inicio, fim = regra.split(":")
        a = datetime.date(ano, *map(int, inicio.split("-")))
        b = datetime.date(ano, *map(int, fim.split("-")))
        return a, b
    mes, dia = map(int, regra.split("-"))
    d = datetime.date(ano, mes, dia)
    return d, d


def titulo(linha, ano):
    """Nos aniversários com ano de fundação, acrescenta o número: '6.º Aniversário da ...'."""
    desde = linha.get("desde", "").strip()
    if desde:
        return f"{ano - int(desde)}.º {linha['nome']}"
    return linha["nome"]


def eventos_do_ano(linhas, ano):
    eventos = []
    for l in linhas:
        inicio, fim = calcular(l["regra"], ano)
        eventos.append({**l, "titulo": titulo(l, ano), "inicio": inicio, "fim": fim})
    return sorted(eventos, key=lambda e: (e["inicio"], e["titulo"]))


# ══════════════════════════════════════════════════════════════════════════════
#  CALENDÁRIO (.ics)
# ══════════════════════════════════════════════════════════════════════════════

def _escapar(texto):
    return (texto.replace("\\", "\\\\").replace(";", "\\;")
                 .replace(",", "\\,").replace("\n", "\\n"))


def _dobrar(linha):
    """Linhas de no máximo 75 octetos, como pede a norma iCalendar (RFC 5545)."""
    dados = linha.encode("utf-8")
    if len(dados) <= 75:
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


def gerar_ics(linhas, anos):
    agora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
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
                f"DTSTAMP:{agora}",
                f"DTSTART;VALUE=DATE:{e['inicio']:%Y%m%d}",
                f"DTEND;VALUE=DATE:{e['fim'] + datetime.timedelta(days=1):%Y%m%d}",
                f"SUMMARY:{_escapar(PREFIXO + e['titulo'])}",
                f"DESCRIPTION:{_escapar(chr(10).join(descricao))}",
                f"CATEGORIES:{_escapar(e['categoria'])}",
                "TRANSP:TRANSPARENT",  # não aparece como "ocupado" na agenda
                "END:VEVENT",
            ]
    saida.append("END:VCALENDAR")
    os.makedirs(os.path.dirname(FICHEIRO_ICS), exist_ok=True)
    with open(FICHEIRO_ICS, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(_dobrar(l) for l in saida) + "\r\n")


# ══════════════════════════════════════════════════════════════════════════════
#  LISTA ANUAL (.md)
# ══════════════════════════════════════════════════════════════════════════════

def _data_por_extenso(inicio, fim):
    if inicio == fim:
        return f"{inicio.day} de {MESES[inicio.month - 1]}"
    return f"{inicio.day} a {fim.day} de {MESES[fim.month - 1]}"


def gerar_lista(linhas, ano):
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
        md.append(f"| {_data_por_extenso(e['inicio'], e['fim'])} | {dia} | {e['titulo']} | {e['categoria']} | {e.get('publicado', '')} |")
    os.makedirs(PASTA_LISTAS, exist_ok=True)
    with open(os.path.join(PASTA_LISTAS, f"{ano}.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


# ══════════════════════════════════════════════════════════════════════════════

def main():
    linhas = ler_datas()
    if len(sys.argv) > 1:
        anos = [int(a) for a in sys.argv[1:]]
    else:
        hoje = datetime.date.today().year
        anos = [hoje - 1, hoje, hoje + 1, hoje + 2]
    gerar_ics(linhas, anos)
    for ano in anos:
        gerar_lista(linhas, ano)
    print(f"{len(linhas)} datas | anos: {', '.join(map(str, anos))}")
    print(f"Calendário: {os.path.relpath(FICHEIRO_ICS, PASTA)}")
    print(f"Listas: {', '.join(f'listas/{a}.md' for a in anos)}")


if __name__ == "__main__":
    main()
