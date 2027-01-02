# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind four-word score check on saved native timing. No changes to any delivery."""
from collections import Counter

import numpy as np

from cw01_stock import check
from cw45_audit import MARKER
from cw62_audio import scores, margins, encode
from cw63_score import EPS, SIZE, subtract
from cw63_word import decode


def scan(words):
    """Search every bit, including across a word boundary. Never repair or pad."""
    check(len(words) <= 4 and all(0 <= w < 2**40 for w in words), 'word extent')
    bits = ''.join(f'{w:040b}' for w in words)
    marker = ''.join(f'{b:08b}' for b in MARKER)
    pos = bits.find(marker)
    aligned = pos >= 0 and pos % 8 == 0
    payload = bytes(int(bits[i:i+8], 2) for i in range(0, pos, 8)) if aligned else None
    return pos, payload, pos >= 0 and '1' not in bits[pos+32:]


def trace(lines):
    stock = lines[2].split()
    if stock[2] != '1' or stock[4:10] != '1 0 1 7 17 1'.split():
        return None
    end = next(i for i, s in enumerate(lines) if s.startswith(('local ', 'observer ')))
    native = [s.split() for s in lines[4:end] if s.startswith('0 ') and len(s.split()) == 7]
    if not native or int(native[0][-1]) < 0 or float(stock[15]) < 0:
        return None
    return round(float(stock[15])), int(native[0][-1])


def measure(x, timing, basis, pulse, binary):
    """Inputs exclude the label, expected length, other native words and end flag."""
    if timing is None:
        return None
    start, first = timing
    count = min(4, (len(x)-start)//SIZE)
    if count < 2:
        return None
    check(start >= 0 and 0 <= first < 2**40, 'training')
    corrected, _ = subtract(x, start)
    training = x[start:start+SIZE]
    metrics = []
    for i in range(count):
        at = start+SIZE*i
        _, score = scores(np.concatenate((training, x[at:at+SIZE])), 0, first, basis, pulse)
        metrics.append(score)
    _, alt = scores(corrected, start, first, basis, pulse)
    values = decode(binary, metrics+[alt])
    raw = tuple(values[:-1])
    adjusted = (raw[0], values[-1], *raw[2:])
    return raw, adjusted, alt


def grade(result, lines, msg, mode, basis):
    """Compare with native and truth only after decoding all available samples."""
    t = Counter()
    if result is None:
        t['skipped_'+mode] += 1
        return t
    raw, adjusted, alt = result
    control = mode in ('cut', 'partial', 'null', 'nullcw', 'other')
    if control:
        t['checked_'+mode] += 1
        t['control_end'] += int(any(scan(w)[0] >= 0 for w in (raw, adjusted)))
        return t
    if mode == 'clean':
        t['clean_bad'] += int(scan(adjusted) != (8*len(msg), msg, True))
        t['clean_checked'] += 1
        return t
    stock = lines[2].split()
    native = int(lines[-1].split()[-1])
    actual = int(stock[11])
    exact = (actual == 8*len(msg) and stock[10] == '1' and bytes.fromhex(stock[17]) == msg)
    truth = int.from_bytes(msg[5:10], 'big')
    t['frames'] = 1
    t['four_words'] = int(len(adjusted) == 4)
    t['native2_available'] = int(native >= 0)
    t['native2_correct'] = int(native == truth)
    t['native_end'] = int(actual >= 0)
    t['native_exact'] = int(exact)
    for name, words in (('raw', raw), ('adjusted', adjusted)):
        pos, payload, fill = scan(words)
        good = pos == 8*len(msg) and payload == msg and fill
        t[name+'_word'] = int(words[1] == truth)
        t[name+'_position'] = int(pos == 8*len(msg))
        t[name+'_exact'] = int(good)
        t[name+'_no_end'] = int(pos < 0)
        t[name+'_bad_end'] = int(pos >= 0 and not good)
        t[name+'_lost'] = int(exact and not good)
        t[name+'_extra'] = int(good and not exact)
        t[name+'_bit_errors'] = (words[1] ^ truth).bit_count()
        t[name+'_end_bit'] = pos
    if native >= 0 and native != adjusted[1]:
        d = margins(alt, encode(native, basis), encode(adjusted[1], basis))
        t['conflict'] = 1
        t['correct_support'] = int(min(d) > EPS and adjusted[1] == truth)
        t['false_support'] = int(min(d) > EPS and adjusted[1] != truth)
        t['conflict_on_delivery'] = int(actual >= 0)
        t['damaged_native'] = int(native == truth)
        t['repaired_word'] = int(adjusted[1] == truth)
    return t
