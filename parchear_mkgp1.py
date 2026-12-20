#!/usr/bin/env python3
"""Parche para Mario Kart Arcade GP (versión pasada a Triforce Type 1, SBKP) en un mueble sin volante con fuerza.

Cambia varias cosas, palabra a palabra, comprobando antes que cada una es la esperada (si no, no toca nada):

1. Error E20 (Wheel error): no comprueba la placa del volante con fuerza (puerto serie) aunque STEERING POWER
   esté en ON. Salto incondicional en el bucle principal, antes de leer el estado del volante.
2. Valores de fábrica de GAME OPTIONS: STEERING POWER OFF, CAMERA OFF, GAME MODE NON CARD GAME y CARD R/W OFF.
   La Triforce tiene una sola memoria de ajustes para todos los juegos: al cargar otro juego de Sega (F-Zero AX...)
   la borra, y Mario Kart vuelve a sus valores de fábrica. Con el parche, esos valores ya sirven para este mueble.
3. IP de la NetDIMM: no llama a acModifyMyIPaddr (Mario Kart ponía la NetDIMM en 192.168.29.150 + 2 * (PCB ID - 1),
   y la Raspberry dejaba de verla en su IP de siempre). La llamada se cambia por "resultado 0" (bien).
4. Sin la espera de 60 s de LINK PCB ID al arrancar.
5. Free play: la biblioteca de Sega lee el byte de free play de la configuracion de monedas (0x80577747); se fuerza
   a 1 en sus cinco lecturas, aunque otro juego borre COIN ASSIGNMENTS.

Uso:  python3 parchear_mkgp1.py ENTRADA SALIDA      (.bin o .bin.gz; con --comprobar solo mira, sin escribir)
No incluye ni descarga el juego: se aplica a tu propia imagen.
"""
import gzip
import struct
import sys

# direccion: (palabra original, palabra nueva, que hace)
PATCHES = {
    0x800302B8: (0x4082003C, 0x4800003C, "E20: bne -> b, sin comprobar el volante con fuerza"),
    0x8007909C: (0x98850022, 0x98650022, "fabrica: STEERING POWER = 0 (OFF) en vez de 2"),
    0x800790A0: (0x98C50025, 0x98650025, "fabrica: CAMERA = 0 (OFF) en vez de 1 (ON)"),
    0x800790C8: (0x98C50024, 0x98650024, "fabrica: CARD R/W = 0 (OFF) en vez de 1 (ON)"),
    0x800790CC: (0x98C50023, 0x98650023, "fabrica: GAME MODE = 0 (NON CARD GAME) en vez de 1"),
    0x80078EAC: (0x481DCE29, 0x38600000, "IP: sin acModifyMyIPaddr (1)"),
    0x8007ACE0: (0x481DAFF5, 0x38600000, "IP: sin acModifyMyIPaddr (2)"),
    0x801B0E28: (0x38000E10, 0x38000001, "red: cuenta atras de LINK PCB ID de 1 cuadro en vez de 3600 (60 s)"),
    0x8024C9E0: (0x88030007, 0x38000001, "free play (biblioteca de Sega): texto de creditos"),
    0x8024CD38: (0x881F0007, 0x38000001, "free play: no descuenta creditos"),
    0x8024CE10: (0x881F0007, 0x38000001, "free play: siempre hay creditos"),
    0x8024CEC8: (0x88040007, 0x38000001, "free play (4)"),
    0x8024D0D8: (0x88030007, 0x38000001, "free play (5)"),
}
IMAGE_SIZE = 402653184


def load(path):
    with open(path, "rb") as f:
        head = f.read(2)
    opener = gzip.open if head == b"\x1f\x8b" else open
    with opener(path, "rb") as f:
        return bytearray(f.read())


def dol_map(img):
    """[(direccion, tamano, posicion en el fichero)] de las secciones del DOL (cabecera de disco GameCube)."""
    dol = struct.unpack(">I", img[0x420:0x424])[0]
    offs = struct.unpack(">18I", img[dol:dol + 72])
    addrs = struct.unpack(">18I", img[dol + 72:dol + 144])
    sizes = struct.unpack(">18I", img[dol + 144:dol + 216])
    return [(addrs[i], sizes[i], dol + offs[i]) for i in range(18) if sizes[i]]


def file_offset(secs, addr):
    for base, size, fo in secs:
        if base <= addr < base + size:
            return fo + addr - base
    raise ValueError(f"0x{addr:08X} no esta en el DOL")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--comprobar" in sys.argv
    if len(args) != (1 if check else 2):
        print(__doc__)
        return 2
    img = load(args[0])
    if img[0:6] != b"RELSAB" or len(img) != IMAGE_SIZE:
        print("No parece la imagen de Mario Kart Arcade GP para Type 1 (SBKP); no toco nada.")
        return 1
    secs = dol_map(img)
    todo, done = [], 0
    for addr, (old, new, what) in PATCHES.items():
        fo = file_offset(secs, addr)
        cur = struct.unpack(">I", img[fo:fo + 4])[0]
        if cur == new:
            done += 1
            print(f"  ya puesto   {addr:08X}  {what}")
        elif cur == old:
            todo.append((fo, new))
            print(f"  a parchear  {addr:08X}  {what}")
        else:
            print(f"  DISTINTO    {addr:08X}  {cur:08X} (esperaba {old:08X}); no toco nada")
            return 1
    if check:
        return 0
    for fo, new in todo:
        img[fo:fo + 4] = struct.pack(">I", new)
    out = args[1]
    if out.endswith(".gz"):
        with gzip.open(out, "wb", 6) as f:
            f.write(img)
    else:
        with open(out, "wb") as f:
            f.write(img)
    print(f"{out}: {len(todo)} cambios, {done} ya estaban")
    return 0


if __name__ == "__main__":
    sys.exit(main())
