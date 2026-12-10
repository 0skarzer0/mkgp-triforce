# Mario Kart Arcade GP en Sega Triforce (mueble de Crazy Taxi)

Notas para jugar a Mario Kart Arcade GP en una **Triforce Type 1** montada en un mueble que no es el de Namco (aquí,
un Crazy Taxi con volante de potenciómetro). Forma parte de
[triforce-crazytaxi](https://github.com/0skarzer0/triforce-crazytaxi). No incluye ninguna imagen del juego.

## Estado
| Paso | Resultado |
|---|---|
| Carga por red (imagen parcheada para Type 1) | Funciona en la placa real |
| Arranque | Se para en **E20 Wheel error** ("Please call an attendant") |

## Error E20
El mueble de Namco lleva una placa para el volante con fuerza (force feedback). Mario Kart habla con ella por un
**puerto serie** de la placa base, no por JVS. El mueble de Crazy Taxi no la tiene, así que la comprobación falla.
Los botones, los pedales y el volante (analógico) sí van por JVS.

Remedio a probar: menú de test → *Game options* → *Steering power* = **OFF**. Según los foros de coleccionistas,
así el juego deja de comprobar el volante (se pierde la fuerza, que este mueble no tiene). Si no basta, el plan B es
un parche que se salte la comprobación (como el de
[coremaven para Mario Kart GP 2](https://github.com/coremaven/Mario-Kart-Arcade-GP-2---Skip-Checks-Patch), pensado
para Dolphin) o responder por el puerto serie como lo haría la placa del volante.

## Carga
- WiPi: la DIMM tiene que estar como tipo "Sega Triforce" y la imagen en `/boot/roms` en `.bin.gz` (lo pide
  `netdimm_send`). En `romsinfo.csv`, sistema "Sega Triforce".
- Tras cargar Mario Kart, la NetDIMM puede cambiar de IP (vimos 192.168.29.150): hasta apagar y encender, la Pi
  necesita una IP de esa red para hablar con ella.
