"""Testes do gerador do calendário. Correr com: python3 -m unittest discover -s testes -v"""

import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gerar  # noqa: E402

D = datetime.date


class TestRegras(unittest.TestCase):
    def test_pascoa(self):
        conhecidas = {2024: D(2024, 3, 31), 2025: D(2025, 4, 20), 2026: D(2026, 4, 5),
                      2027: D(2027, 3, 28), 2028: D(2028, 4, 16), 2038: D(2038, 4, 25)}
        for ano, data in conhecidas.items():
            self.assertEqual(gerar.domingo_de_pascoa(ano), data, ano)

    def test_data_fixa(self):
        self.assertEqual(gerar.calcular("06-05", 2027), (D(2027, 6, 5), D(2027, 6, 5)))

    def test_primeira_segunda(self):
        self.assertEqual(gerar.calcular("primeira-segunda:10", 2026)[0], D(2026, 10, 5))
        self.assertEqual(gerar.calcular("primeira-segunda:10", 2025)[0], D(2025, 10, 6))
        self.assertEqual(gerar.calcular("primeira-segunda:06", 2026)[0], D(2026, 6, 1))  # o dia 1 é segunda

    def test_ultimo_sabado(self):
        self.assertEqual(gerar.calcular("ultimo-sabado:03", 2026)[0], D(2026, 3, 28))
        self.assertEqual(gerar.calcular("ultimo-sabado:10", 2026)[0], D(2026, 10, 31))  # o último dia é sábado

    def test_intervalo(self):
        self.assertEqual(gerar.calcular("intervalo:09-16:09-22", 2027), (D(2027, 9, 16), D(2027, 9, 22)))

    def test_regras_invalidas(self):
        for regra in ["13-01", "6-5", "02-30", "intervalo:09-22:09-16", "intervalo:09-16",
                      "primeira-segunda:13", "ultimo-sabado:3", "texto"]:
            with self.subTest(regra=regra), self.assertRaises(ValueError):
                gerar.calcular(regra, 2025)

    def test_29_de_fevereiro_so_em_anos_bissextos(self):
        self.assertEqual(gerar.calcular("02-29", 2024)[0], D(2024, 2, 29))
        with self.assertRaises(ValueError):
            gerar.calcular("02-29", 2025)


class TestValidacao(unittest.TestCase):
    CABECALHO = ";".join(gerar.COLUNAS)

    def _ler(self, *linhas):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("\n".join([self.CABECALHO, *linhas]) + "\n")
        self.addCleanup(os.remove, f.name)
        return gerar.ler_datas(f.name)

    def test_datas_csv_real_e_valido(self):
        linhas = gerar.ler_datas()
        self.assertGreater(len(linhas), 0)

    def test_ponto_e_virgula_a_mais(self):
        with self.assertRaisesRegex(gerar.ErroDados, "';' a mais"):
            self._ler("x;Nome;06-05;Tema;;;;;nota com ; a mais")

    def test_id_repetido(self):
        with self.assertRaisesRegex(gerar.ErroDados, "repetido"):
            self._ler("x;A;06-05;Tema;;;;;", "x;B;06-06;Tema;;;;;")

    def test_coluna_obrigatoria_vazia(self):
        with self.assertRaisesRegex(gerar.ErroDados, "'nome' está vazia"):
            self._ler("x;;06-05;Tema;;;;;")

    def test_regra_invalida(self):
        with self.assertRaisesRegex(gerar.ErroDados, "regra"):
            self._ler("x;A;31-12;Tema;;;;;")

    def test_fonte_e_desde(self):
        with self.assertRaisesRegex(gerar.ErroDados, "https://") as ctx:
            self._ler("x;A;06-05;Tema;;21;;http://exemplo.pt;")
        self.assertIn("'desde'", str(ctx.exception))

    def test_cabecalho_errado(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("id;nome\n")
        self.addCleanup(os.remove, f.name)
        with self.assertRaisesRegex(gerar.ErroDados, "cabeçalho"):
            gerar.ler_datas(f.name)


class TestCalendario(unittest.TestCase):
    def setUp(self):
        self.linhas = gerar.ler_datas()
        self.anos = [2026, 2027]
        self.texto = gerar.conteudo_ics(self.linhas, self.anos, datetime.datetime(2026, 12, 1, tzinfo=datetime.UTC))

    def test_linhas_com_no_maximo_75_octetos_e_crlf(self):
        self.assertTrue(self.texto.endswith("\r\n"))
        self.assertNotIn("\n", self.texto.replace("\r\n", ""))
        for linha in self.texto.split("\r\n"):
            self.assertLessEqual(len(linha.encode("utf-8")), 75, linha)

    def test_um_evento_por_data_e_por_ano_com_uid_unico(self):
        uids = [linha for linha in self.texto.split("\r\n") if linha.startswith("UID:")]
        self.assertEqual(len(uids), len(self.linhas) * len(self.anos))
        self.assertEqual(len(uids), len(set(uids)))

    def test_prefixo_e_aniversario_numerado(self):
        self.assertIn(f"SUMMARY:{gerar.PREFIXO}6.º Aniversário da Fundação Mestre Casais", self.texto)

    def test_nao_regrava_se_so_mudar_o_dtstamp(self):
        with tempfile.TemporaryDirectory() as pasta:
            destino = os.path.join(pasta, "c.ics")
            antes = datetime.datetime(2026, 12, 1, tzinfo=datetime.UTC)
            depois = datetime.datetime(2027, 1, 1, tzinfo=datetime.UTC)
            self.assertTrue(gerar.gerar_ics(self.linhas, self.anos, destino, antes))
            self.assertFalse(gerar.gerar_ics(self.linhas, self.anos, destino, depois))
            with open(destino, encoding="utf-8") as f:
                self.assertIn("DTSTAMP:20261201T000000Z", f.read())


class TestLista(unittest.TestCase):
    def test_lista_tem_todas_as_datas(self):
        linhas = gerar.ler_datas()
        texto = gerar.conteudo_lista(linhas, 2027)
        self.assertIn(f"{len(linhas)} datas", texto)
        self.assertEqual(texto.count("\n| ") - texto.count("\n| Data |"), len(linhas))

    def test_intervalo_entre_meses(self):
        self.assertEqual(gerar._data_por_extenso(D(2027, 9, 28), D(2027, 10, 2)),
                         "28 de setembro a 2 de outubro")


if __name__ == "__main__":
    unittest.main()
