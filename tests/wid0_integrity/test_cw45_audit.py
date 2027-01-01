# SPDX-License-Identifier: GPL-3.0-or-later
from unittest import TestCase

from cw45_audit import check_words, state


class MarkerAudit(TestCase):
    def test_full_extent(self):
        for size in (14, 15):
            msg = bytes(range(size))
            body = (msg+bytes.fromhex('4b65a5b2')).ljust(20, b'\x00')
            words = [(int.from_bytes(body[j:j+5], 'big'),)*3 for j in range(0, 20, 5)]
            check_words(words, msg)
            for pos in range(160):
                index, bit = divmod(pos, 40)
                for stage in range(3):
                    changed = words.copy()
                    values = list(changed[index])
                    values[stage] ^= 1 << bit
                    changed[index] = tuple(values)
                    with self.assertRaises(ValueError):
                        check_words(changed, msg)
            with self.assertRaises(ValueError):
                check_words(words[:-1], msg)

    def test_correct_end_bad_payload(self):
        for size in (14, 15):
            msg = bytes(range(size))
            row = ('0 0 1 1925 1 0 1 7 17 1 1 0 4 3 1 8837 nine-fixed -').split()
            row[11], row[17] = str(8*size), msg.hex()
            self.assertEqual(state(row, msg), 'E')
            row[17] = (msg[:-1]+b'\xff').hex()
            self.assertEqual(state(row, msg), 'W')
            row[17], row[11] = msg.hex(), str(8*size-1)
            self.assertEqual(state(row, msg), 'W')
