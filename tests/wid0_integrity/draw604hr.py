# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen stock strata for a six-input diagnostic at word index 2."""
from front604fu import a


def classify(record):
    args,ref,arms=record
    row=arms[0]
    if (args[1]!=-5 or len(ref)<40 or row[:4]!=[1,1,1,4*len(ref)] or row[5]
            or len(row[-1])!=len(ref)):
        return None
    label=a.score(record)
    if label=='EEE':
        return 'exact'
    if label=='WWW':
        return 'damaged' if ref[20:30]!=row[-1][20:30] else 'elsewhere'
    return None


def draw(archive,excluded):
    panel=[]
    for order in (1,2):
        for kind in ('damaged','elsewhere','exact'):
            seeds=(s for s,r in archive.items() if s not in excluded and
                   (1 if s<4900016 else 2)==order and classify(r)==kind)
            seed=min(seeds,key=lambda s:a.sha256(f'604hr-{s}'.encode()).digest())
            panel.append((order,archive[seed][0][:9]))
    assert len({v[0] for _,v in panel})==6
    return panel
