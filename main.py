# Importem llibreries csv i ipaddress
import csv  #  llegir/escriure fitxers separats ;/,
import ipaddress  #  treballar amb IP



class Ruta:
# Representa una ruta amb xarxa, next_hop i interficie.
    def __init__(self, xarxa, next_hop, interficie):
        self.xarxa = ipaddress.ip_network(xarxa)  # converteix el text de xarxa en objecte ip_network, si està malament llança ValueError
        self.next_hop = next_hop  # router al qual s'envia el paquet
        self.interficie = interficie  # interfície de sortida

class Paquet:
# Representa un paquet amb IP d'origen i de destinació.
    def __init__(self, id_paquet, origen, desti):
        self.id = id_paquet  # identificador del paquet

        # converteix IP origen i destinació en objectes ip_address, si estan malament llança ValueError
        self.origen = ipaddress.ip_address(origen)
        self.desti = ipaddress.ip_address(desti)


def llegir_files(nom_fitxer):
# Llegeix un fitxer i retorna una llista de files. Cada fila és una llista de textos.
    files = []  # llista buida on anirem guardant les files vàlides

    # obre el fitxer
    with open(nom_fitxer, encoding="utf-8", newline="") as fitxer:

        # talla cada línia pels i retorna una llista
        for fila in csv.reader(fitxer, delimiter=";"):

            # si  línia és buida  o és la capçalera (comença  #) saltem
            if len(fila) == 0 or fila[0].startswith("#"):
                continue  # saltem

            files.append(fila)  # afegeix fila a la llista

    # si no trobem cap fila amb dades, el fitxer està buit i llancem un error
    if len(files) == 0:
        raise ValueError(f"{nom_fitxer} està buit")

    return files  # retorna la llista de files


def carregar_rutes(nom_fitxer):
# Crea una Ruta per cada fila del fitxer i comprova que no hi hagi xarxes repetides.
    rutes = []  # llista buida on guardarem objectes Ruta

    # cada fila té 3 camps repartim en 3 variables
    for xarxa, next_hop, interficie in llegir_files(nom_fitxer):
        ruta = Ruta(xarxa, next_hop, interficie)  # crea l'objecte Ruta

        # compara la ruta nova amb totes les que ja tenim guardades
        for altra in rutes:
            if altra.xarxa == ruta.xarxa:  # si la xarxa ja hi era, és una ruta duplicada
                raise ValueError(f"Ruta duplicada: {ruta.xarxa}")

        rutes.append(ruta)  # si no està repetida, l'afegim a la llista

    return rutes  # retorna la llista de rutes, en el mateix ordre que el fitxer


def carregar_paquets(nom_fitxer):
# Crea un Paquet per cada fila del fitxer.
    paquets = []  # llista buida on guardarem els objectes Paquet

    # cada fila té 3 camps: identificador, IP d'origen i IP de destinació
    for id_paquet, origen, desti in llegir_files(nom_fitxer):
        paquets.append(Paquet(id_paquet, origen, desti))  # crea el Paquet (i valida les IP) i l'afegeix a la llista

    return paquets  # retorna la llista de paquets


def trobar_ruta(rutes, ip_desti):
# Busca la ruta més específica (prefix més llarg) que conté la IP de destinació.
# La ruta 0.0.0.0/0 conté qualsevol IP però té prefix 0, per tant només guanya si no n'hi ha cap altra: és la ruta per defecte.
    millor = None  # encara no hem trobat cap ruta

    for ruta in rutes:  # recorre totes les rutes una per una
        if ip_desti in ruta.xarxa:  # la IP de destinació és dins d'aquesta xarxa?

            # si és la primera que coincideix, o té un prefix més llarg que la millor fins ara, passa a ser la millor
            if millor is None or ruta.xarxa.prefixlen > millor.xarxa.prefixlen:
                millor = ruta

    # si després de mirar-les totes no n'hi ha cap que coincideixi, llancem un error
    if millor is None:
        raise ValueError(f"No hi ha cap ruta per a {ip_desti}")

    return millor  # retorna la ruta guanyadora


def encaminar(rutes, paquets):
# Decideix la ruta de cada paquet i retorna una llista de resultats (un diccionari per paquet).
    resultats = []  # llista buida on guardarem els resultats

    for paquet in paquets:  # recorre els paquets un per un
        ruta = trobar_ruta(rutes, paquet.desti)  # busca la millor ruta per a la IP de destinació

        # guarda totes les dades del paquet i de la ruta en un diccionari
        # str() torna a convertir els objectes IP i xarxa en text per poder-los escriure al CSV
        resultats.append({
            "id": paquet.id,
            "origen": str(paquet.origen),
            "desti": str(paquet.desti),
            "ruta": str(ruta.xarxa),
            "next_hop": ruta.next_hop,
            "interficie": ruta.interficie,
        })

    return resultats  # retorna la llista de resultats


def comptar_carrega(resultats):
# Compta quants paquets van a cada router i retorna un diccionari {router: nombre de paquets}.
    carrega = {}  # diccionari buit

    for r in resultats:  # recorre tots els resultats
        router = r["next_hop"]  # router al qual va aquest paquet

        if router in carrega:  # si el router ja és al diccionari, li sumem 1
            carrega[router] += 1
        else:  # si encara no hi és, l'afegim amb valor 1
            carrega[router] = 1

    return carrega  # retorna el diccionari amb el recompte


def desar_resultats(nom_fitxer, resultats):
# Desa els resultats en un fitxer CSV.
    camps = ["id", "origen", "desti", "ruta", "next_hop", "interficie"]  # noms de les columnes, en ordre

    # obre el fitxer en mode escriptura ("w"); si ja existia, se sobreescriu
    with open(nom_fitxer, "w", encoding="utf-8", newline="") as fitxer:
        escriptor = csv.DictWriter(fitxer, fieldnames=camps)  # DictWriter escriu diccionaris com a files del CSV
        escriptor.writeheader()  # escriu la primera línia amb els noms de les columnes
        escriptor.writerows(resultats)  # escriu una línia per cada diccionari de resultats


def main():
# Funció principal: llegeix els fitxers, encamina els paquets, desa els resultats i mostra el resum.
    fitxer_rutes = "taula_encaminament.txt"  # fitxer amb la taula d'encaminament
    fitxer_paquets = "llista_paquets.txt"  # fitxer amb la llista de paquets
    sortida = "resultats.csv"  # fitxer on es desaran els resultats
    llindar = 50  # percentatge a partir del qual avisem de saturació

    # intentem fer tot el procés; si alguna cosa falla, el capturem als except
    try:
        rutes = carregar_rutes(fitxer_rutes)
        paquets = carregar_paquets(fitxer_paquets)
        resultats = encaminar(rutes, paquets)
        desar_resultats(sortida, resultats)
    except FileNotFoundError as error:  # algun fitxer no existeix
        print("No s'ha trobat el fitxer:", error.filename)
        return  # acabem el programa
    except ValueError as error:  # dades incorrectes: IP o xarxa mal escrita, ruta duplicada, fitxer buit, fila amb camps de més o de menys...
        print("Error a les dades d'entrada:", error)
        return  # acabem el programa

    # mostra la taula d'encaminament
    print("Taula d'encaminament:")
    for ruta in rutes:
        print(f"  {ruta.xarxa} -> {ruta.next_hop} ({ruta.interficie})")

    # mostra per on surt cada paquet
    print("\nPaquets:")
    for r in resultats:
        print(f"  Paquet {r['id']} -> {r['next_hop']} ({r['interficie']}) per la ruta {r['ruta']}")

    # mostra la càrrega de cada router
    print("\nCàrrega per router:")
    carrega = comptar_carrega(resultats)
    for router, quantitat in carrega.items():  # items() retorna les parelles (router, quantitat)
        percentatge = 100 * quantitat / len(resultats)  # percentatge de paquets que van a aquest router

        avis = ""  # per defecte, sense avís
        if percentatge > llindar:  # si supera el llindar, afegim l'avís
            avis = "  AVÍS: possible saturació"

        print(f"  {router}: {quantitat} paquets ({percentatge:.1f}%){avis}")  # .1f mostra el número amb 1 decimal

    print("\nResultats desats a", sortida)


# només executa main() si aquest fitxer s'executa directament (python main.py),
# no quan un altre fitxer l'importa (per exemple proves.py)
if __name__ == "__main__":
    main()
