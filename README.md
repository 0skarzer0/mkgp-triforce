# Mario Kart Arcade GP en Sega Triforce (mueble de Crazy Taxi)

Notas para jugar a Mario Kart Arcade GP en una **Triforce Type 1** montada en un mueble que no es el de Namco (aquí,
un Crazy Taxi con volante de potenciómetro). Forma parte de
[triforce-crazytaxi](https://github.com/0skarzer0/triforce-crazytaxi). No incluye ninguna imagen del juego.

## Estado
| Paso | Resultado |
|---|---|
| Carga por red (imagen parcheada para Type 1) | Funciona en la placa real |
| E20 Wheel error | Se quita en el test (STEERING POWER y CAMERA en OFF, GAME MODE NON CARD GAME), probado en placa (2026-12-20). Pero se pierde al cargar otro juego de Sega |
| Parche `parchear_mkgp1.py` (E20, valores de fábrica, IP) | Arranca en Dolphin hasta el modo demo sin pedir el lector; en la placa, pendiente |

## Error E20
El mueble de Namco lleva una placa para el volante con fuerza (force feedback). Mario Kart habla con ella por un
**puerto serie** de la placa base, no por JVS. El mueble de Crazy Taxi no la tiene, así que la comprobación falla.
Los botones, los pedales y el volante (analógico) sí van por JVS.

En el menú de test, *Game options*: STEERING POWER = OFF y CAMERA = OFF (y GAME MODE = NON CARD GAME, sin lector de
tarjetas) quitan el error. **Pero la Triforce tiene una sola memoria de ajustes para todos los juegos**: al cargar
otro juego de Sega (F-Zero AX, por ejemplo) la borra, y Mario Kart vuelve a sus valores de fábrica y al E20. El MAME
de Triforce no la toca.

## Parche (`parchear_mkgp1.py`)
Para la imagen de Type 1 `tf-mariokartarcadegp_SBKP` (402.653.184 bytes). Comprueba cada palabra antes de cambiarla y
no toca nada si la imagen es otra. Uso: `python3 parchear_mkgp1.py ENTRADA SALIDA` (`.bin` o `.bin.gz`; `--comprobar`
solo mira).

| Dirección | Cambio |
|---|---|
| 0x800302B8 | Bucle principal: no mira el estado de la placa del volante (sin E20) |
| 0x8007909C, 0x800790A0, 0x800790C8, 0x800790CC | Valores de fábrica de GAME OPTIONS: STEERING POWER OFF, CAMERA OFF, CARD R/W OFF, NON CARD GAME |
| 0x80078EAC, 0x8007ACE0 | No llama a `acModifyMyIPaddr`, la función de la biblioteca de Sega que ponía la NetDIMM en 192.168.29.150 (+2 por PCB ID) |

Dónde está cada cosa, para la versión 2 o para quien siga:
- Ajustes de GAME OPTIONS: estructura en 0x804B3B40, un byte por opción: +0x21 PCB ID, +0x22 STEERING POWER (0 OFF,
  1 ON [LIGHT], 2 ON [NORMAL]), +0x23 GAME MODE (0 NON CARD GAME, 1 CARD GAME), +0x24 CARD R/W (0 OFF, 1 ON), +0x25
  CAMERA (0 OFF, 1 ON), +0x27 SPEEDOMETER (0 KM/H). Valores de fábrica en la función 0x80079048; pantalla en
  0x800782xx.
- Estado del volante: objeto con el código de error en +0x58 ("E20" por defecto, 0x8003AE50) y comprobaciones en
  0x8003AE14 y 0x8003AE48; el bucle principal las mira en 0x800302A0.
- Tabla de IP por PCB ID (placa y cámara): punteros en 0x8036B790; llamadas en 0x80078E24 y 0x8007AC9C.
- **Free play:** el juego no tiene opción propia; las monedas y créditos ("Please insert 1 coin(s)", "CREDIT(S) 0/1")
  salen de la configuración del sistema de la Triforce (menú del SegaBoot). Sin estudiar todavía.

## Carga
- WiPi: la DIMM tiene que estar como tipo "Sega Triforce" y la imagen en `/boot/roms` en `.bin.gz` (lo pide
  `netdimm_send`). En `romsinfo.csv`, sistema "Sega Triforce".
- Sin el parche, tras cargar Mario Kart la NetDIMM cambia de IP (192.168.29.150): hasta apagar y encender, la Pi
  necesita una IP de esa red para hablar con ella. En WiPi lo resuelve el servicio `dimm-alias` de
  [wipi-extras](https://github.com/0skarzer0/wipi-extras) (`install.sh dimm-alias`).
