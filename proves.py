# Importem llibreries ipaddress i unittest
import ipaddress  # crear IP de prova
import unittest  # per fer proves automàtiques

# importem de main.py les classes i funcions que volem provar
from main import Paquet, Ruta, comptar_carrega, encaminar, trobar_ruta

class TestEncaminament(unittest.TestCase):
# Agrupa les proves del simulador. Cada mètode que comença per test_ és una prova.

    def setUp(self):
    # S'executa abans de cada prova: crea una taula petita de 3 rutes.
    # Les rutes estan desordenades a propòsit, per comprovar que trobar_ruta no depèn de l'ordre.
        self.rutes = [
            Ruta("0.0.0.0/0", "Internet", "eth0"),
            Ruta("10.0.0.0/8", "R-Servidors", "eth3"),
            Ruta("10.1.0.0/16", "R-Especific", "eth4"),
        ]

    def test_prefix_mes_llarg(self):
    # 10.1.2.3 és dins de la /8 i de la /16: ha de triar la /16, que és la més específica.
        ruta = trobar_ruta(self.rutes, ipaddress.ip_address("10.1.2.3"))
        self.assertEqual(ruta.next_hop, "R-Especific")  # comprova que el resultat és l'esperat

    def test_xarxa_general(self):
    # 10.9.9.9 només és dins de la /8: ha de triar la /8.
        ruta = trobar_ruta(self.rutes, ipaddress.ip_address("10.9.9.9"))
        self.assertEqual(ruta.next_hop, "R-Servidors")

    def test_ruta_per_defecte(self):
    # 8.8.8.8 no és dins de cap xarxa concreta: ha de sortir per la ruta per defecte 0.0.0.0/0.
        ruta = trobar_ruta(self.rutes, ipaddress.ip_address("8.8.8.8"))
        self.assertEqual(ruta.next_hop, "Internet")

    def test_ip_incorrecta(self):
    # Una IP impossible (300.1.1.1) ha de llançar ValueError en crear el Paquet.
        with self.assertRaises(ValueError):  # la prova passa si el codi de dins llança ValueError
            Paquet("P1", "300.1.1.1", "8.8.8.8")

    def test_sense_ruta(self):
    # Sense ruta per defecte, una IP que no és dins de cap xarxa ha de llançar ValueError.
        rutes = [Ruta("10.0.0.0/8", "R-Servidors", "eth3")]
        with self.assertRaises(ValueError):
            trobar_ruta(rutes, ipaddress.ip_address("8.8.8.8"))

    def test_carrega(self):
    # Dos paquets cap al mateix router: el recompte ha de donar 2 per a aquest router.
        paquets = [Paquet("P1", "1.1.1.1", "10.9.9.9"),
                   Paquet("P2", "1.1.1.1", "10.9.9.8")]
        resultats = encaminar(self.rutes, paquets)
        self.assertEqual(comptar_carrega(resultats), {"R-Servidors": 2})


# només executa les proves si aquest fitxer s'executa directament (python proves.py)
if __name__ == "__main__":
    unittest.main(verbosity=2)  # verbosity=2 mostra el nom de cada prova i si ha passat
