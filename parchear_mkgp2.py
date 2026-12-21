#!/usr/bin/env python3
"""Parche para Mario Kart Arcade GP 2 (versión pasada a Triforce Type 1, SBNL) en un mueble sin volante con fuerza.

Lo mismo que parchear_mkgp1.py, con las direcciones de GP2 (el código es casi idéntico al de GP1):

1. Error E20 (Wheel error): el bucle principal no comprueba la placa del volante con fuerza (puerto serie), aunque
   STEERING POWER esté en OFF (sin esto sale E20 igual).
2. Valores de fábrica de GAME OPTIONS (estructura en 0x805986C0, función 0x80073B78): STEERING POWER OFF, CAMERA OFF,
   GAME MODE NON CARD GAME y CARD R/W OFF; centro del volante 0x83C0 (el medido en el mueble de Crazy Taxi con GP1).
3. IP de la NetDIMM: no llama a acModifyMyIPaddr (0x8029194C).
4. Sin la espera de 60 s de LINK PCB ID al arrancar.
5. Free play: las cinco lecturas del byte de free play de la configuración de monedas (0x80690AA7) dan "sí".

6. Mandos del mueble de Crazy Taxi: tabla JVS -> botones en 0x803F50D8 (como en GP1): ITEM con START o palanca
   arriba, CANCEL con palanca abajo.
7. Luz de START = luz de ITEM (mismo código que GP1, en 0x80036938).

Uso:  python3 parchear_mkgp2.py ENTRADA SALIDA      (.bin o .bin.gz; con --comprobar solo mira, sin escribir)
No incluye ni descarga el juego: se aplica a tu propia imagen.
"""
import gzip
import struct
import sys

# direccion: (palabra original, palabra nueva, que hace)
PATCHES = {
    0x8002C9DC: (0x4082003C, 0x4800003C, "E20: bne -> b, sin comprobar el volante con fuerza"),
    0x80073BD4: (0x98850022, 0x98650022, "fabrica: STEERING POWER = 0 (OFF) en vez de 2"),
    0x80073BD8: (0x98C50025, 0x98650025, "fabrica: CAMERA = 0 (OFF) en vez de 1 (ON)"),
    0x80073C08: (0x98C50024, 0x98650024, "fabrica: CARD R/W = 0 (OFF) en vez de 1 (ON)"),
    0x80073C0C: (0x98C50023, 0x98650023, "fabrica: GAME MODE = 0 (NON CARD GAME) en vez de 1"),
    0x80073C58: (0x38E07FFF, 0x60A783C0, "fabrica: centro del volante 0x83C0 en vez de 0x7FFF (r5 vale 0 ahi)"),
    0x800739DC: (0x4821DF71, 0x38600000, "IP: sin acModifyMyIPaddr (1)"),
    0x80075A98: (0x4821BEB5, 0x38600000, "IP: sin acModifyMyIPaddr (2)"),
    0x80084850: (0x38000E10, 0x38000001, "red: cuenta atras de LINK PCB ID de 1 cuadro en vez de 3600 (60 s)"),
    0x802886E8: (0x88030007, 0x38000001, "free play (1)"),
    0x802889B0: (0x881F0007, 0x38000001, "free play (2): no descuenta creditos"),
    0x80288A88: (0x881F0007, 0x38000001, "free play (3): siempre hay creditos"),
    0x80288B40: (0x88040007, 0x38000001, "free play (4)"),
    0x80288D50: (0x88030007, 0x38000001, "free play (5)"),
    0x803F50D8: (0x00000200, 0x00000210, "mandos: CANCEL = boton 1 o palanca abajo (JVS byte 0 0x10)"),
    0x803F50F0: (0x00002000, 0x000020A0, "mandos: ITEM = boton 5, palanca arriba (0x20) o START (0x80)"),
    0x80036938: (0x801F0008, 0x881F0024, "luz de START (salida JVS 0x80) = luz de ITEM (0x04)"),
    0x8003693C: (0x2C000000, 0x5400067E, "  clrlwi r0,r0,25"),
    0x80036940: (0x40820010, 0x50002E30, "  rlwimi r0,r0,5,24,24"),
    0x80036944: (0x881F0024, 0x981F0024, "  stb r0,0x24(r31)"),
    0x80036948: (0x5400067E, 0x981F0025, "  stb r0,0x25(r31)"),
    0x8003694C: (0x981F0024, 0x60000000, "  nop"),
    0x80036950: (0x881F0024, 0x60000000, "  nop"),
    0x80036954: (0x981F0025, 0x60000000, "  nop"),
}
IMAGE_SIZE = 503316480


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
        print("No parece la imagen de Mario Kart Arcade GP 2 para Type 1 (SBNL); no toco nada.")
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
