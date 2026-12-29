import io
import struct
import unittest
import zipfile

from scripts.verify_android_16kb import check_elf, verify


def elf(align=0x4000, offset=0, load_size=0x8000, relro_size=None):
    # One writable LOAD at 0x4000, optionally protected by GNU_RELRO.
    segments = [(1, 6, offset, 0x4000, 0, 0, load_size, align)]
    if relro_size is not None:
        segments.append((0x6474E552, 4, offset, 0x4000, 0, 0, relro_size, 1))
    header = struct.pack(
        "<16sHHIQQQIHHHHHH", b"\x7fELF\x02\x01", 3, 183, 1, 0, 64, 0, 0,
        64, 56, len(segments), 0, 0, 0,
    )
    return header + b"".join(struct.pack("<IIQQQQQQ", *s) for s in segments)


def archive(entries):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as bundle:
        for name, content in entries.items():
            bundle.writestr(name, content)
    return data


class AndroidPageSizeTest(unittest.TestCase):
    def test_supported_relro_layouts(self):
        for binary in [elf(), elf(relro_size=0x4000), elf(load_size=0x1000, relro_size=0x1000)]:
            check_elf(io.BytesIO(binary))

    def test_rejects_trailing_writable_data(self):
        with self.assertRaisesRegex(ValueError, "GNU_RELRO"):
            check_elf(io.BytesIO(elf(relro_size=0x1000)))

    def test_rejects_small_alignment_and_mismatched_offset(self):
        for binary in [elf(align=0x1000), elf(offset=0x1000)]:
            with self.assertRaisesRegex(ValueError, "LOAD"):
                check_elf(io.BytesIO(binary))

    def test_checks_apk_and_all_bundle_modules(self):
        self.assertEqual(verify(archive({"lib/arm64-v8a/libok.so": elf()})), 1)
        with self.assertRaisesRegex(ValueError, "feature/lib/x86_64/libbad.so"):
            verify(archive({
                "base/lib/arm64-v8a/libok.so": elf(),
                "feature/lib/x86_64/libbad.so": elf(relro_size=0x1000),
            }))

    def test_empty_and_truncated_archives_do_not_pass(self):
        with self.assertRaisesRegex(ValueError, "no arm64"):
            verify(archive({"base/lib/x86/lib32.so": elf()}))
        with self.assertRaisesRegex(ValueError, "libbad.so"):
            verify(archive({"lib/arm64-v8a/libbad.so": b""}))
