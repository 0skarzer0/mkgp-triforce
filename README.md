# Mario Kart Arcade GP 1 y 2 en Sega Triforce (mueble de Crazy Taxi)

Cómo jugar a Mario Kart Arcade GP y Mario Kart Arcade GP 2 en una **Triforce Type 1** montada en un mueble que no es el de Namco (aquí, un
Crazy Taxi: volante de potenciómetro sin motor, acelerador, freno, palanca de dos posiciones y START con luz).
Forma parte de [triforce-crazytaxi](https://github.com/0skarzer0/triforce-crazytaxi). **No incluye ninguna imagen del
juego**: los scripts se aplican a la tuya.

- GP 1: `parchear_mkgp1.py` (todo lo de abajo hasta "Si la imagen es otra").
- GP 2: `parchear_mkgp2.py` (sección [Mario Kart Arcade GP 2](#mario-kart-arcade-gp-2-parchear_mkgp2py)).
- Para otra versión: `buscar_direcciones.py` (sección [Si la imagen es otra](#si-la-imagen-es-otra-otra-versión)).

## Estado de GP 1 (todo probado en la placa real, 2026-12-20)
| Qué | Resultado |
|---|---|
| Carga por red (imagen pasada a Type 1, `tf-mariokartarcadegp_SBKP`) | Funciona |
| Sin error E20 (Wheel error) | Funciona |
| La NetDIMM no cambia de IP (la Raspberry la sigue viendo) | Funciona |
| Sin la espera de 60 s de "LINK PCB ID: 1 OK ... CHECKING" | Funciona |
| Free play aunque otro juego borre COIN ASSIGNMENTS | Funciona |
| START y palanca arriba = ITEM, palanca abajo = CANCEL | Funciona |
| Luz de START encendida cuando el juego enciende la de ITEM | Funciona |
| Volante "LEFT OK" en el test | Con *I/F INITIALIZE* funciona (probado). El centro medido va también de fábrica en el parche: tras cargar F-Zero AX y volver, salen los dos OK sin calibrar (probado en placa, 2026-12-20) |

## Receta: parchear una imagen desde cero (GP 1; la de GP 2 es igual)
1. **Imagen de partida:** `tf-mariokartarcadegp_SBKP.bin`, la de Mario Kart Arcade GP 1 pasada a Type 1 (la que trae
   WiPi), de **402.653.184 bytes**, empieza por `RELSAB`. Vale también comprimida (`.bin.gz`). Si es otra versión, el
   script no toca nada (ver "Si la imagen es otra").
2. **Comprobar** que es la esperada, sin escribir nada:
   ```
   python3 parchear_mkgp1.py --comprobar tf-mariokartarcadegp_SBKP.bin
   ```
   Cada línea dice `a parchear` (palabra original), `ya puesto` (ya parcheada) o `DISTINTO` (otra imagen: para).
3. **Parchear** (si la salida acaba en `.gz` la comprime, que es lo que pide WiPi):
   ```
   python3 parchear_mkgp1.py tf-mariokartarcadegp_SBKP.bin tf-mariokartarcadegp_SBKP.bin.gz
   ```
   Debe acabar en `24 cambios, 0 ya estaban`. Se puede pasar sobre una imagen ya parcheada en parte: solo pone lo que
   falta.
4. **Llevarla a WiPi:** guarda antes la original (p. ej. en `/boot/roms/_test/`) y copia la parcheada a `/boot/roms/`
   con el mismo nombre. En `romsinfo.csv`, sistema "Sega Triforce" (WiPi restaura ese CSV de `/boot/config` al
   arrancar: hay que editar las dos copias). La DIMM, como tipo "Sega Triforce".
5. **Calibración:** el parche ya trae de fábrica el centro del volante de este mueble. Si en I/O TEST no sale "LEFT OK"
   o "RIGHT OK" (otro volante, otro potenciómetro): **GO TO [I/F] INITIALIZE**, volante a tope a la derecha y a la
   izquierda, acelerador y freno a fondo, soltar, volante al centro y **SERVICE** para guardar. Se guarda en la memoria
   de ajustes de la placa (se pierde si otro juego de Sega la borra; entonces vuelve el valor de fábrica del parche).
   Para otro mueble, cambiar el valor de 0x800790F8 (ver "Calibración del volante").
6. **Comprobar en el test:** SWITCH TEST (START y palanca arriba = ITEM BUTTON ON, palanca abajo = CANCEL BUTTON ON),
   LAMP TEST (al encender ITEM se enciende también START). En la demo debe salir FREE PLAY.

Para volver atrás basta con copiar la original otra vez a `/boot/roms/`.

## Qué cambia el parche (`parchear_mkgp1.py`)
Solo palabras sueltas del programa principal (el DOL dentro de la imagen). El script busca el DOL por la cabecera del
disco (puntero en 0x420), convierte cada dirección a posición en el fichero y **comprueba la palabra original antes de
escribir**.

| Dirección | Original → nueva | Qué hace |
|---|---|---|
| 0x800302B8 | `bne` → `b` | Bucle principal: no mira el estado de la placa del volante con motor (sin E20) |
| 0x8007909C, 0x800790A0, 0x800790C8, 0x800790CC | `stb r4/r6` → `stb r3` (0) | Valores de fábrica de GAME OPTIONS: STEERING POWER OFF, CAMERA OFF, CARD R/W OFF, NON CARD GAME |
| 0x800790F8 | `li r5,0x7FFF` → `ori r5,r0,0x83C0` | Centro del volante de fábrica = el del mueble de Crazy Taxi (r0 vale 0 ahí; `li` no sirve porque 0x83C0 saldría negativo) |
| 0x80078EAC, 0x8007ACE0 | `bl acModifyMyIPaddr` → `li r3,0` | No cambia la IP de la NetDIMM (la ponía en 192.168.29.150 + 2 por PCB ID) |
| 0x801B0E28 | `li r0,3600` → `li r0,1` | Cuenta atrás de LINK PCB ID de 1 cuadro en vez de 60 s |
| 0x8024C9E0, 0x8024CD38, 0x8024CE10, 0x8024CEC8, 0x8024D0D8 | `lbz r0,7(rX)` → `li r0,1` | Las cinco lecturas del byte de free play dan "sí" |
| 0x80366758 | 0x0200 → 0x0210 | Tabla de botones: CANCEL = botón 1 **o palanca abajo** |
| 0x80366770 | 0x2000 → 0x20A0 | Tabla de botones: ITEM = botón 5 **o palanca arriba o START** |
| 0x8003A1FC-0x8003A218 | 8 instrucciones | Byte de luces: el bit 0x80 (luz de START) copia el 0x04 (luz de ITEM) |

El código nuevo de las luces (sustituye a "si no hay volante con motor, apaga 0x80; copia +0x24 a +0x25"):
```
8003A1FC  lbz    r0,0x24(r31)        ; byte de luces
8003A200  clrlwi r0,r0,25            ; quita 0x80
8003A204  rlwimi r0,r0,5,24,24       ; 0x80 = 0x04 (luz de ITEM)
8003A208  stb    r0,0x24(r31)        ; lo que se manda por JVS
8003A20C  stb    r0,0x25(r31)
8003A210  nop x3
```
Nadie salta al medio de ese bloque (comprobado), solo a su principio.

## Calibración del volante
I/F INITIALIZE guarda, con el volante y los pedales sueltos, sus lecturas en reposo en la estructura de ajustes
(0x804B3B40): **+0x38 centro del volante** (de fábrica 0x7FFF), +0x40 reposo del freno y +0x44 del gas (de fábrica 0),
+0x3C 0x1FF (del volante con motor). Los extremos no se guardan. En el test cada valor sale como (lectura − reposo) /
64. Con 0x7FFF este mueble daba 16 en el centro, +432 a la derecha y −379 a la izquierda (sin LEFT OK); calibrado, +416
y −392 (con los dos OK): el centro está unos 15 pasos de 64 a la derecha, 0x7FFF + 15 × 64 = **0x83C0**. Para otro
mueble: mirar el valor del centro en I/O TEST con el parche, N, y poner 0x83C0 + N × 64 en la palabra nueva de
0x800790F8 (`0x6005xxxx`, `ori r5,r0,xxxx`).

## Por qué hace falta cada cosa
- **E20:** el mueble de Namco lleva una placa para el volante con motor (force feedback) que Mario Kart busca por un
  **puerto serie** de la placa base, no por JVS. El de Crazy Taxi no la tiene. Botones, pedales y volante sí van por
  JVS.
- **Valores de fábrica:** la Triforce tiene **una sola memoria de ajustes para todos los juegos**. Al cargar otro juego
  de Sega (F-Zero AX...) la borra y Mario Kart vuelve a sus valores de fábrica (motor y cámara en ON → E20). El MAME de
  Triforce no la toca. Por eso no basta con cambiarlo en el test: se cambian los valores de fábrica. (La calibración
  del volante también vive en esa memoria: por eso su centro va de fábrica en el parche.)
- **IP:** al arrancar, Mario Kart pone la NetDIMM en 192.168.29.150 (aunque LINK esté en OFF) y la Raspberry deja de
  verla en 10.0.0.3 hasta apagar y encender. Sin el parche, el servicio `dimm-alias` de
  [wipi-extras](https://github.com/0skarzer0/wipi-extras) (`install.sh dimm-alias`) lo arregla desde la Pi.
- **Free play:** el juego no tiene opción propia. Usa la de COIN ASSIGNMENTS del menú del sistema (SegaBoot), que
  **también se borra** al cargar otro juego de Sega.
- **Mandos:** el juego espera botones ITEM y CANCEL en el volante; el mueble de Crazy Taxi da START y la palanca
  (arriba/abajo del jugador 1).

## Mapa del juego (para otra versión o para quien siga)
Bases de datos pequeños: r2 = 0x805C14E0, r13 = 0x805BDE20.

- **GAME OPTIONS:** estructura en 0x804B3B40, un byte por opción: +0x21 PCB ID, +0x22 STEERING POWER (0 OFF, 1 ON
  [LIGHT], 2 ON [NORMAL]), +0x23 GAME MODE (0 NON CARD GAME, 1 CARD GAME), +0x24 CARD R/W (0 OFF, 1 ON), +0x25 CAMERA
  (0 OFF, 1 ON), +0x27 SPEEDOMETER. Valores de fábrica en la función 0x80079048; pantalla en 0x800782xx (tabla de
  textos en 0x80369ED8, entradas de 12 bytes {columna, fila, texto}).
- **Volante con motor:** objeto con el código de error en +0x58 ("E20" por defecto, 0x8003AE50); comprobaciones en
  0x8003AE14 y 0x8003AE48; el bucle principal las mira en 0x800302A0-0x800302F4.
- **IP:** `acModifyMyIPaddr` en 0x80255CD4, llamada en 0x80078EAC y 0x8007ACE0; tabla de IP por PCB ID en 0x8036B790.
- **LINK PCB ID:** contador en -0x54C8(r13), puesto en 0x801B0E28; se descuenta en 0x801B0BD4 (también se salta con
  ITEM + CANCEL); pantalla en 0x801B0A6C.
- **Monedas y free play:** la biblioteca de Sega copia la configuración de monedas del sistema a 0x80577740 (0x20
  bytes; valores por defecto en 0x803636D8). El **byte +7 es free play** (1 = sí). Lo leen 0x8024C9E0 (texto
  "CREDIT(S) %d/%d", formato en r2+0x458), 0x8024CD38 (descontar créditos), 0x8024CE10 (¿hay créditos?), 0x8024CEC8 y
  0x8024D0D8. Créditos por jugador en 0x80577760 + 16 * jugador.
- **Botones:** 0x8003C580 arma cada cuadro la palabra de botones del juego con la palabra JVS del jugador
  (0x804B3668 + 8 * jugador, **byte0 | byte1 << 8**) y la tabla de 0x80366758, 5 parejas {máscara JVS, bits del
  juego}:

  | Máscara JVS | Botón JVS | Bits del juego |
  |---|---|---|
  | 0x0200 (→ 0x0210) | botón 1 (+ abajo) | 0x0400 CANCEL |
  | 0x8000 | botón 3 | 0x0040 |
  | 0x4000 | botón 4 | 0x0080 |
  | 0x2000 (→ 0x20A0) | botón 5 (+ arriba, START) | 0x2001 ITEM |
  | 0x1000 | botón 6 | 0x2002 ITEM |

  Fuera de la tabla: SERVICE (byte0 0x40) → 0x800, TEST (sistema 0x80) → 0x1000. En el byte 0 de JVS: START 0x80,
  SERVICE 0x40, arriba 0x20, abajo 0x10, izquierda 0x08, derecha 0x04, botón 1 0x02, botón 2 0x01. La palanca del
  mueble de Crazy Taxi es arriba (adelante) / abajo (atrás). Se empieza a jugar pisando el acelerador.
- **Test de botones y luces:** SWITCH TEST en 0x80076A4C (pregunta ITEM con 0x2000 y CANCEL con 0x400 por el método
  +0x24 del objeto de mandos); LAMP TEST en 0x80076780; textos en 0x802F4294-0x802F45B4.
- **Luces:** byte en +0x24 del objeto del volante (puntero en -0x59F0(r13)); 0x8003B30C enciende y 0x8003B2FC apaga
  por máscara. Se manda como salida JVS de 1 byte en 0x8003A238. Bits: 0x04 ITEM, 0x08 CANCEL; el 0x80 el juego solo
  lo deja con el volante con motor, y en el mueble de Crazy Taxi es la luz de START (probado).

## Si la imagen es otra (otra versión)
Las direcciones no valdrán, pero el método sí. Primero `buscar_direcciones.py` (busca el código de alrededor de cada
cambio de un parche ya hecho; ver cómo se hizo GP 2). Para lo que no encuentre:
1. Sacar el DOL: puntero en 0x420 de la imagen; cabecera DOL de 18 secciones (posiciones, direcciones, tamaños).
2. Desensamblar con [capstone](https://www.capstone-engine.org/) (PowerPC 32 big endian). Las cadenas se cargan con
   `lis`/`addi` o con `addi rX,r2,...` / `r13`; buscar quién las usa lleva al código.
3. Pistas por cadena: "E20" (error del volante), `acModifyMyIPaddr` (nombre en la biblioteca), "LINK PCB ID",
   `%s%d/%d` (créditos), "ITEM BUTTON"/"CANCEL BUTTON"/"LAMP TEST" (tablas del test de E/S). Para los botones, buscar
   `ori` con 0x1000/0x800 cerca del código que lee el JVS: al lado está la tabla de botones.
4. Probar en Dolphin (tiene Mario Kart GP en su lista de Triforce) con una carpeta de usuario propia (`-u`) para no
   mezclar la memoria de ajustes; borrar `Triforce/tribackup_*.bin` simula la memoria borrada por otro juego. Dolphin
   no tiene la palanca ni las luces del mueble: eso solo se ve en la placa.
5. Añadir las parejas {dirección: (palabra original, nueva, qué hace)} a `PATCHES` en el script; con `--comprobar`
   se ve enseguida si alguna palabra original está mal.

## Mario Kart Arcade GP 2 (`parchear_mkgp2.py`)
### Estado (todo probado en la placa real, 2026-12-21)
| Qué | Resultado |
|---|---|
| Carga por red (imagen pasada a Type 1, `tf-mariokartarcadegp2_SBNL`) | Funciona |
| Sin error E20 (sin el parche sale **aunque STEERING POWER esté en OFF**) | Funciona |
| Sin la espera de "LINK PCB ID: 1 OK" | Funciona |
| Free play | Funciona |
| START y palanca arriba = ITEM, palanca abajo = CANCEL | Funciona |
| Luz de START encendida cuando el juego enciende la de ITEM | Funciona |
| Volante y pedales (mismo centro de fábrica que GP 1) | Funciona |
| La NetDIMM no cambia de IP | Funciona |

### Receta
1. **Imagen de partida:** `tf-mariokartarcadegp2_SBNL.bin` (GP 2 pasado a Type 1, la que trae WiPi),
   **503.316.480 bytes**, empieza por `RELSAB`; vale también `.bin.gz`. MD5 de la imagen sin comprimir que se usó:
   `49f7c315e087d7265aea097592357673`.
2. **Comprobar:** `python3 parchear_mkgp2.py --comprobar tf-mariokartarcadegp2_SBNL.bin.gz` (todas las líneas
   `a parchear`, ninguna `DISTINTO`).
3. **Parchear en el PC**, no en la Raspberry: con 500 MB en memoria la Pi se queda sin RAM y el sistema mata el
   proceso (`Killed`). Necesita Python 3, nada más:
   ```
   python3 parchear_mkgp2.py tf-mariokartarcadegp2_SBNL.bin tf-mariokartarcadegp2_SBNL.bin.gz
   ```
   Debe acabar en `24 cambios, 0 ya estaban`.
4. **Llevarla a WiPi:** guardar la original (p. ej. `/boot/roms/_test/`) y copiar la parcheada a `/boot/roms/` con el
   mismo nombre (por `scp`/SFTP; ~350 MB). La entrada de `romsinfo.csv` no cambia.
5. **Ajustes:** no hace falta tocar GAME OPTIONS. Si el volante no da LEFT OK / RIGHT OK en I/O TEST, *GO TO [I/F]
   INITIALIZE* como en GP 1.

### Qué cambia (24 palabras, las mismas 24 que en GP 1)
| Dirección GP 2 | Equivalente GP 1 | Qué hace |
|---|---|---|
| 0x8002C9DC | 0x800302B8 | E20: `bne` → `b` en el bucle principal, no mira la placa del volante con motor |
| 0x80073BD4, 0x80073BD8, 0x80073C08, 0x80073C0C | 0x8007909C, 0x800790A0, 0x800790C8, 0x800790CC | Fábrica: STEERING POWER OFF, CAMERA OFF, CARD R/W OFF, NON CARD GAME (`stb r4/r6` → `stb r3`, que vale 0) |
| 0x80073C58 | 0x800790F8 | Fábrica: centro del volante 0x83C0: `li r7,0x7FFF` → `ori r7,r5,0x83C0` (aquí el registro que vale 0 es r5, no r0) |
| 0x800739DC, 0x80075A98 | 0x80078EAC, 0x8007ACE0 | `bl acModifyMyIPaddr` (0x8029194C) → `li r3,0` |
| 0x80084850 | 0x801B0E28 | LINK PCB ID: `li r0,3600` → `li r0,1` |
| 0x802886E8, 0x802889B0, 0x80288A88, 0x80288B40, 0x80288D50 | 0x8024C9E0, 0x8024CD38, 0x8024CE10, 0x8024CEC8, 0x8024D0D8 | Free play: `lbz r0,7(rX)` → `li r0,1` |
| 0x803F50D8 | 0x80366758 | Tabla de botones: CANCEL 0x0200 → 0x0210 (+ palanca abajo) |
| 0x803F50F0 | 0x80366770 | Tabla de botones: ITEM 0x2000 → 0x20A0 (+ palanca arriba + START) |
| 0x80036938-0x80036954 | 0x8003A1FC-0x8003A218 | Luz de START = luz de ITEM (las mismas 8 instrucciones) |

### Mapa de GP 2 (para quien siga)
- Bases de datos pequeños: r2 = 0x806D9EC0, r13 = 0x806D6980 (las pone el arranque en 0x8000332C).
- **Volante con motor:** "E20" en 0x806D2070 (`addi r3,r2,-0x7E50` en 0x800375B0); objeto con el código en +0x58;
  comprobaciones 0x80037550 y 0x8003758C; bucle principal 0x8002C9C4-0x8002CA18 (idéntico al de GP 1).
- **GAME OPTIONS:** estructura en 0x805986C0, función de valores de fábrica 0x80073B78. Bytes: +0x21 PCB ID, +0x22
  STEERING POWER, +0x23 GAME MODE, +0x24 CARD R/W, +0x25 CAMERA (igual que GP 1); +0x34 centro del volante. GP 2 añade
  en pantalla VS BONUS e ITEM BUTTON (BLUE&RED).
- **Monedas:** configuración del sistema copiada a 0x80690AA0 (byte +7 = free play).
- **Botones:** tabla de parejas {máscara JVS, bit del juego} en 0x803F50D8. Respecto a GP 1 cambian algunos bits del
  juego (0x8400 en vez de 0x0400, 0x6001/0x6002 en vez de 0x2001/0x2002: el segundo botón de ITEM), pero las máscaras
  JVS que se tocan son las mismas.

### Cómo se sacó (para repetirlo con otra versión)
1. `buscar_direcciones.py parchear_mkgp1.py IMAGEN_GP1 IMAGEN_GP2` encontró solo 17 de las 24 (las que tienen el mismo
   código alrededor). Las palabras `bl` salen "DISTINTA" porque cambia el destino: es normal.
2. Las que faltaban, a mano con capstone:
   - **Fábrica (CARD R/W, GAME MODE, centro):** buscar el código que escribe 0x20, 0x21 y 0x22 seguidos sobre el
     mismo registro (`stb ...,0x2N(r5)`); en GP 2 hay un byte más (+0x29) y cambia el orden, pero la lógica es la
     misma. Para saber qué byte es cada opción, ver quién lee cada byte (+0x25 lo lee solo el arranque de la cámara).
   - **Free play (1), (4), (5):** buscar `lbz rX,7(rY)` seguido de `cmplwi rX,1` cerca de los otros dos: la dirección
     base (0x80690AA0) se carga con `lis`/`addi` justo antes.
   - **Tabla de botones (CANCEL):** buscar la secuencia de parejas de GP 1 (`8000 0040 4000 0080 ...`) en los datos.
3. Antes de escribir nada, desensamblar cada dirección y comparar con la de GP 1; después `--comprobar`.
4. Probado directamente en la placa (sin Dolphin).

## Carga
- WiPi: la DIMM como tipo "Sega Triforce" y la imagen en `/boot/roms` en `.bin.gz` (lo pide `netdimm_send`).
- El menú de juegos de la Triforce ([wipi-extras/osm-triforce](https://github.com/0skarzer0/wipi-extras)) la lanza y
  vuelve al menú desde la web con el juego en marcha.
