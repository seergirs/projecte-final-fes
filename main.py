
import csv
import ipaddress
import sys


class Ruta:
    # Una entrada de la taula d'encaminament.

    def __init__(self, xarxa, next_hop, interficie):
        # Llança ValueError si la xarxa o la màscara són incorrectes
        self.xarxa = ipaddress.ip_network(xarxa)
        self.next_hop = next_hop
        self.interficie = interficie


class Paquet:
    # Un paquet amb IP d'origen i de destinació.

    def __init__(self, id_paquet, origen, desti):
        # Llança ValueError si alguna IP és incorrecta
        self.id = str(id_paquet).strip()
        self.origen = ipaddress.ip_address(origen)
        self.desti = ipaddress.ip_address(desti)


def llegir_csv(nom_fitxer):
    # Llegeix CSV separats per comes o punt i coma i normalitza les capçaleres.
    equivalencies = {
        "xarxa_desti": "xarxa",
        "next_hop": "next_hop",
        "interficie": "interficie",
        "id_paquet": "id",
        "ip_origen": "ip_origen",
        "ip_destinacio": "ip_desti",
    }
    with open(nom_fitxer, encoding="utf-8", newline="") as fitxer:
        mostra = fitxer.read(4096)
        fitxer.seek(0)
        separador = ";" if ";" in mostra.partition("\n")[0] else ","
        lector = csv.DictReader(fitxer, delimiter=separador)
        camps = [
            equivalencies.get(
                camp.strip().lstrip("#").strip().casefold(),
                camp.strip().lstrip("#").strip().casefold(),
            )
            for camp in lector.fieldnames or []
        ]
        files = [
            {camp: (valor or "").strip() for camp, valor in zip(camps, fila.values())}
            for fila in lector
            if fila and any(valor and valor.strip() for valor in fila.values())
        ]
    if len(files) == 0:
        raise ValueError(f"{nom_fitxer} està buit")
    return files


def carregar_rutes(nom_fitxer):
    # Llegeix les rutes, comprova duplicades i les ordena de més a menys específica.
    rutes = []
    xarxes = []
    for fila in llegir_csv(nom_fitxer):
        ruta = Ruta(fila["xarxa"], fila["next_hop"], fila["interficie"])
        if ruta.xarxa in xarxes:
            raise ValueError(f"Ruta duplicada: {ruta.xarxa}")
        xarxes.append(ruta.xarxa)
        rutes.append(ruta)
    rutes.sort(key=lambda r: r.xarxa.prefixlen, reverse=True)
    return rutes


def carregar_paquets(nom_fitxer):
    # Llegeix els paquets i retorna una llista d'objectes Paquet.
    paquets = []
    for fila in llegir_csv(nom_fitxer):
        paquets.append(Paquet(fila["id"], fila["ip_origen"], fila["ip_desti"]))
    return paquets


def trobar_ruta(rutes, ip_desti):
    # Prefix més llarg: com que les rutes estan ordenades, val la primera que coincideix.

    # La ruta 0.0.0.0/0 (Internet) coincideix amb tot, per tant fa de ruta per defecte.
   
    for ruta in rutes:
        if ip_desti in ruta.xarxa:
            return ruta
    raise ValueError(f"No hi ha cap ruta per a {ip_desti}")


def encaminar(rutes, paquets):
    # Retorna una fila de resultat (diccionari) per cada paquet.
    resultats = []
    for paquet in paquets:
        ruta = trobar_ruta(rutes, paquet.desti)
        resultats.append({
            "id": paquet.id,
            "origen": str(paquet.origen),
            "desti": str(paquet.desti),
            "ruta": str(ruta.xarxa),
            "next_hop": ruta.next_hop,
            "interficie": ruta.interficie,
        })
    return resultats


def comptar_carrega(resultats):
    # Retorna un diccionari {router: nombre de paquets}.
    carrega = {}
    for r in resultats:
        carrega[r["next_hop"]] = carrega.get(r["next_hop"], 0) + 1
    return carrega


def desar_resultats(nom_fitxer, resultats):
    # Desa els resultats en un CSV.
    camps = ["id", "origen", "desti", "ruta", "next_hop", "interficie"]
    with open(nom_fitxer, "w", encoding="utf-8", newline="") as fitxer:
        escriptor = csv.DictWriter(fitxer, fieldnames=camps)
        escriptor.writeheader()
        escriptor.writerows(resultats)


def executar_proves():
    #Proves ràpides amb assert (bloc 13).
    rutes = [Ruta("10.1.0.0/16", "R-Especific", "eth4"),
             Ruta("10.0.0.0/8", "R-Servidors", "eth3"),
             Ruta("0.0.0.0/0", "Internet", "eth0")]  # ja ordenades
    ip = lambda text: Paquet(1, "1.1.1.1", text).desti

    assert trobar_ruta(rutes, ip("10.1.2.3")).next_hop == "R-Especific"  # prefix més llarg
    assert trobar_ruta(rutes, ip("10.9.9.9")).next_hop == "R-Servidors"
    assert trobar_ruta(rutes, ip("8.8.8.8")).next_hop == "Internet"      # ruta per defecte
    try:
        Paquet(1, "300.1.1.1", "8.8.8.8")
        assert False, "havia de fallar amb una IP incorrecta"
    except ValueError:
        pass
    paquets = [Paquet(1, "1.1.1.1", "10.9.9.9"), Paquet(2, "1.1.1.1", "10.9.9.8")]
    assert comptar_carrega(encaminar(rutes, paquets)) == {"R-Servidors": 2}
    print("Totes les proves han passat.")


def main():
    args = sys.argv[1:]
    if args == ["proves"]:
        executar_proves()
        return
    fitxer_rutes = args[0] if len(args) > 0 else "taula_encaminament.txt"
    fitxer_paquets = args[1] if len(args) > 1 else "llista_paquets.txt"
    sortida = args[2] if len(args) > 2 else "resultats.csv"
    llindar = float(args[3]) if len(args) > 3 else 50.0

    try:
        rutes = carregar_rutes(fitxer_rutes)
        paquets = carregar_paquets(fitxer_paquets)
        resultats = encaminar(rutes, paquets)
        desar_resultats(sortida, resultats)
    except FileNotFoundError as error:
        print("No s'ha trobat el fitxer:", error.filename)
        return
    except (ValueError, KeyError) as error:
        print("Error a les dades d'entrada:", error)
        return

    print("Taula d'encaminament:")
    for ruta in rutes:
        print(f"  {ruta.xarxa} -> {ruta.next_hop} ({ruta.interficie})")

    print("\nPaquets:")
    for r in resultats:
        print(f"  Paquet {r['id']} → {r['next_hop']} ({r['interficie']}) per la ruta {r['ruta']}")

    print("\nCàrrega per router:")
    carrega = comptar_carrega(resultats)
    for router, quantitat in carrega.items():
        percentatge = 100 * quantitat / len(resultats)
        avis = "  AVÍS: possible saturació" if percentatge > llindar else ""
        print(f"  {router}: {quantitat} paquets ({percentatge:.1f}%){avis}")
    print("\nResultats desats a", sortida)


if __name__ == "__main__":
    main()
