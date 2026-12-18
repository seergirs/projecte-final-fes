# Projecte final de Fonaments d'Enginyeria de Software

Simulador d'encaminament de paquets.

## Descripció

El programa simula un router que llegeix una taula d'encaminament i una llista de paquets. Decideix per quina ruta surt cada paquet aplicant la regla del prefix més llarg, desa els resultats en un CSV i mostra quants paquets rep cada router.

## Execució

```
python main.py
```

El programa llegeix `taula_encaminament.txt` i `llista_paquets.txt`, que han de ser a la mateixa carpeta que `main.py`. Els resultats es desen a `resultats.csv`, que conté una fila per paquet amb l'identificador, les IP d'origen i de destinació, la ruta aplicada, el next hop i la interfície. El `resultats.csv` del repositori és només un exemple generat per una execució.

## Proves

```
python proves.py
```

Les proves comproven la regla del prefix més llarg, la ruta per defecte, el rebuig d'IP incorrectes, el cas sense cap ruta possible i el recompte de càrrega.

## Flux principal

1. Llegir la taula d'encaminament i crear un objecte `Ruta` per cada fila.
2. Llegir la llista de paquets i crear un objecte `Paquet` per cada fila.
3. Per cada paquet, buscar la ruta més específica que conté la IP de destinació.
4. Desar els resultats a `resultats.csv`.
5. Mostrar la càrrega de cada router i avisar si supera el 50 %.

## Canvis respecte de la L2

Durant el desenvolupament hem hagut de modificar el disseny previst a la L2:

- Tot el codi és a `main.py`, en lloc dels mòduls separats que teníem previstos.
- No hi ha una classe `RoutingTable` ni s'ordenen les rutes: el programa recorre tota la taula i es queda amb la ruta de prefix més llarg que conté la IP de destinació.
- Els fitxers d'entrada són fitxers de text separats per punt i coma (`;`). Les línies que comencen per `#` es consideren capçalera i les línies buides s'ignoren.

## Dificultats

- Aplicar la regla del prefix més llarg: quan una IP pertany a diverses xarxes (per exemple `10.0.0.0/8` i `10.20.30.0/24`), cal triar la de prefix més gran.
- Llegir fitxers amb capçalera marcada amb `#` i línies buides entre les files.
- Validar les IP i les xarxes. S'ha resolt amb el mòdul `ipaddress`, que llança `ValueError` si una adreça o una màscara no són correctes.
- Detectar rutes duplicades a la taula.

## Feina pendent

- Acceptar també fitxers separats per comes.
- Permetre triar els fitxers d'entrada i de sortida des de la terminal.
- Afegir més proves: rutes duplicades, fitxers buits o mal formats i una prova d'integració que llegeixi els fitxers i comprovi el CSV generat.
- Decidir si el next hop `0.0.0.0` (xarxa connectada directament) s'ha de comptar com a router en el càlcul de càrrega.
- Permetre configurar el llindar de saturació.

## Ús d'intel·ligència artificial

Hem utilitzat eines d'intel·ligència artificial, sobretot per informar-nos de com podíem fer les proves de l'execució principal i desenvolupar el fitxer `proves.py`. Hem revisat i comprès el codi resultant.
 
