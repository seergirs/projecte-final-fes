Projecte final de Fonaments del Software
Simulador d'encaminament de paquets
 
DESCRIPCIÓ

El programa simula un router que llegeix una taula d'encaminament i una llista de
paquets. Decideix per quina ruta surt cada paquet aplicant la regla del prefix
més llarg, desa els resultats en un CSV i mostra quants paquets rep cada router.

 
EXECUCIÓ
 
    python main.py
 
El programa llegeix taula_encaminament.txt i llista_paquets.txt, que han de
ser a la mateixa carpeta. Els camps se separen amb punt i coma (;), les línies
que comencen per # es consideren capçalera i les línies buides s'ignoren.
Els resultats es desen a resultats.csv.
Hem agut d'afegir i modificar els moduls previstos a l'inici del projecte. 
 
PROVES
 
    python proves.py
 
Amb motiu de desenvolupar l'algoritme del fitexer proves 
ens hem recolsat en inteligencia artificial, sobretot per informar-nos com 
podiem realitzar proves de la nostre execució principal.
Comproven la regla del prefix més llarg, la ruta per defecte, el rebuig d'IP
incorrectes, el cas sense cap ruta possible i el recompte de càrrega.
 
 
FLUX PRINCIPAL
 
1. Llegir la taula d'encaminament i crear un objecte Ruta per cada fila.
2. Llegir la llista de paquets i crear un objecte Paquet per cada fila.
3. Per cada paquet, buscar la ruta més específica que conté la IP de destinació.
4. Desar els resultats a resultats.csv.
5. Mostrar la càrrega de cada router i avisar si supera el 50 %.
 
 
DIFICULTATS
 
- Aplicar la regla del prefix més llarg: quan una IP pertany a diverses xarxes
  (per exemple 10.0.0.0/8 i 10.20.30.0/24), cal triar la de prefix més gran.
- Llegir fitxers amb capçalera marcada amb # i línies buides entre les files.
- Validar les IP i les xarxes. S'ha resolt amb el mòdul ipaddress, que llança
  ValueError si una adreça o una màscara no són correctes.
- Detectar rutes duplicades a la taula.
 
 
FEINA PENDENT
 
- Acceptar també fitxers separats per comes.
- Permetre triar els fitxers d'entrada i de sortida des de la terminal.
- Afegir més proves: rutes duplicades, fitxers buits o mal formats i una prova
  d'integració que llegeixi els fitxers i comprovi el CSV generat.
- Decidir si el next hop 0.0.0.0 (xarxa connectada directament) s'ha de
  comptar com a router en el càlcul de càrrega.
- Permetre configurar el llindar de saturació.
 
