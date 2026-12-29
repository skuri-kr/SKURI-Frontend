"""Check 64-bit Android ELF segments in an AAB or APK, using only Python 3."""

import argparse
import re
import struct
import sys
import zipfile

PAGE = 16 * 1024
PT_LOAD = 1
PT_GNU_RELRO = 0x6474E552
PF_W = 2
ELF64 = struct.Struct("<16sHHIQQQIHHHHHH")
PROGRAM_HEADER = struct.Struct("<IIQQQQQQ")


def check_elf(stream):
    ident, _, _, _, _, phoff, _, _, _, phentsize, phnum, *_ = ELF64.unpack(
        stream.read(ELF64.size)
    )
    if not ident.startswith(b"\x7fELF\x02\x01") or phentsize != PROGRAM_HEADER.size:
        raise ValueError("expected little-endian ELF64 program headers")

    stream.seek(phoff)
    loads = []
    relro_ends = []
    for _ in range(phnum):
        kind, flags, offset, address, _, _, size, align = PROGRAM_HEADER.unpack(
            stream.read(PROGRAM_HEADER.size)
        )
        if kind == PT_LOAD:
            if align < PAGE or align & (align - 1) or (address - offset) % PAGE:
                raise ValueError(f"LOAD alignment {align:#x} at {address:#x}, offset {offset:#x}")
            loads.append((address, address + size, flags))
        elif kind == PT_GNU_RELRO:
            relro_ends.append(address + size)

    if not loads:
        raise ValueError("missing LOAD segment")
    # Rounding up read-only protection must not cover subsequent writable data.
    for end in relro_ends:
        if end % PAGE and any(lo < end < hi and flags & PF_W for lo, hi, flags in loads):
            raise ValueError(f"GNU_RELRO ends at {end:#x} before writable data in LOAD")


def verify(path):
    checked = 0
    failures = []
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            if not re.fullmatch(r"(?:[^/]+/)?lib/(arm64-v8a|x86_64)/[^/]+\.so", entry.filename):
                continue
            checked += 1
            try:
                with archive.open(entry) as stream:
                    check_elf(stream)
            except (ValueError, struct.error) as error:
                failures.append(f"{entry.filename}: {error}")
    if not checked:
        raise ValueError("no arm64-v8a or x86_64 libraries found")
    if failures:
        raise ValueError("\n".join(failures))
    return checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="+", help="Android app bundle or APK")
    failed = False
    for path in parser.parse_args().archive:
        try:
            print(f"{path}: {verify(path)} ELF libraries passed 16 KB checks")
        except (ValueError, OSError, zipfile.BadZipFile) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))
