#!/usr/bin/env python3
"""Busca en otra imagen de Mario Kart (GP 2, otra versión...) dónde está cada cambio de un parche ya hecho.

Para cada dirección de PATCHES del parche de referencia, toma el código de alrededor en la imagen de referencia y lo
busca en la otra (con los saltos `b`/`bl` enmascarados, porque su destino cambia de una versión a otra). Prueba
ventanas de 32, 16 y 8 bytes. Así se sacaron casi todas las direcciones de parchear_mkgp2.py a partir de las de GP1.

Uso:  python3 buscar_direcciones.py parchear_mkgp1.py IMAGEN_GP1 IMAGEN_OTRA

Resultado por línea:
  unica    -> la dirección equivalente y la palabra que hay ahí (debe ser la "original" del parche; en un `bl` sale
              DISTINTA porque cambia el destino del salto: es normal)
  varias   -> el código se repite (p. ej. funciones de biblioteca): mirar a mano con un desensamblador
  ninguna  -> el código cambió: buscar a mano (cadena de texto, función que la usa...)
Siempre hay que mirar el resultado desensamblado (capstone, PowerPC 32 big endian) antes de dar algo por bueno.
Lee la imagen entera en memoria: en una Raspberry con poca RAM, usarlo en el PC.
"""
import gzip
import importlib.util
import re
import struct
import sys


def load(path):
    with open(path, "rb") as f:
        head = f.read(2)
    opener = gzip.open if head == b"\x1f\x8b" else open
    with opener(path, "rb") as f:
        return f.read()


def dol_sections(img):
    dol = struct.unpack(">I", img[0x420:0x424])[0]
    offs = struct.unpack(">18I", img[dol:dol + 72])
    addrs = struct.unpack(">18I", img[dol + 72:dol + 144])
    sizes = struct.unpack(">18I", img[dol + 144:dol + 216])
    return [(addrs[i], sizes[i], dol + offs[i]) for i in range(18) if sizes[i]]


def flat(img):
    """Memoria del DOL como un bloque (base, bytes)."""
    secs = dol_sections(img)
    lo = min(a for a, _, _ in secs)
    hi = max(a + s for a, s, _ in secs)
    mem = bytearray(hi - lo)
    for a, s, fo in secs:
        mem[a - lo:a - lo + s] = img[fo:fo + s]
    return lo, bytes(mem)


def mask_branches(b):
    out = bytearray()
    for i in range(0, len(b) - 3, 4):
        x = struct.unpack(">I", b[i:i + 4])[0]
        if x >> 26 == 18:          # b / bl: el destino cambia entre versiones
            x &= 0xFC000003
        out += struct.pack(">I", x)
    return bytes(out)


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    spec = importlib.util.spec_from_file_location("ref", sys.argv[1])
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    base1, mem1 = flat(load(sys.argv[2]))
    base2, mem2 = flat(load(sys.argv[3]))
    m2 = mask_branches(mem2)
    for addr, (old, _new, what) in ref.PATCHES.items():
        res = "ninguna"
        for back, n in ((16, 32), (8, 16), (4, 8)):
            o = addr - base1 - back
            pat = mask_branches(mem1[o:o + n])
            hits = [m.start() for m in re.finditer(re.escape(pat), m2) if m.start() % 4 == 0]
            if len(hits) == 1:
                a2 = base2 + hits[0] + back
                cur = struct.unpack(">I", mem2[a2 - base2:a2 - base2 + 4])[0]
                same = "igual" if cur == old else f"DISTINTA (esperaba {old:08X})"
                res = f"unica    0x{a2:08X}  palabra {cur:08X} {same}  (ventana {n} bytes)"
                break
            if len(hits) > 1:
                res = "varias   " + " ".join(f"0x{base2 + h + back:08X}" for h in hits[:6])
                break
        print(f"0x{addr:08X}  {res}  | {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
