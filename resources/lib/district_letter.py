"""The letter bar of the library: goes to the first title with a letter.
RunScript(script.district.helper,letter,<A-Z or #>)

# stands for numbers and signs. Without a title for the letter it is the next one in the list.
"""
import unicodedata

import xbmc

from district_common import builtin, info_label, info_labels

VIEWS = (500, 501, 503, 505, 509, 504, 508, 50)  # those with the bar (DS_LetterBarOn in Includes_Views.xml)
STEP = 24  # labels read with one call


def rank(letter):
    """The place of a sort letter: 0 numbers and signs, 1-26 A-Z, 27 other scripts."""
    base = unicodedata.normalize('NFKD', letter)[:1].upper()
    if 'A' <= base <= 'Z':
        return ord(base) - 64
    return 27 if base.isalpha() else 0


def first(start, count, read, wanted):
    """The position of the first title for the letter. start: that of the first title, read: the sort letters at some
    positions."""
    low, high = start, count - 1  # the title is between them
    ends = [rank(letter) for letter in read([low, high])]
    down = ends[0] > ends[1]

    def reached(place):
        return place <= wanted if down else place >= wanted

    while True:
        step = max(1, -(-(high - low) // STEP))
        spots = sorted({*range(low, high, step), high})
        places = [rank(letter) for letter in read(spots)]
        if places != sorted(places, reverse=down):
            break  # folders come first: two sorted lists
        at = next((i for i, place in enumerate(places) if reached(place)), None)
        if at is None:
            return high
        if at == 0 or spots[at] - spots[at - 1] == 1:
            return spots[at]
        low, high = spots[at - 1], spots[at]
    places = []
    for i in range(start, count, STEP):
        places += [rank(letter) for letter in read(range(i, min(i + STEP, count)))]
    if wanted in places:
        return start + places.index(wanted)
    return start + next((i for i, place in enumerate(places) if reached(place)), len(places) - 1)


def main(args):
    letter = args[0] if args else ''
    view = next((view for view in VIEWS if xbmc.getCondVisibility('Control.IsVisible(%d)' % view)), None)
    if not letter or view is None:
        return
    count = info_label('Container(%d).NumAllItems' % view)
    count = int(count) if count.isdigit() else 0
    start = 1 if xbmc.getCondVisibility('Container(%d).HasParent' % view) else 0  # ".."
    if count <= start:
        return

    def read(positions):
        return info_labels(*('Container(%d).ListItemAbsolute(%d).SortLetter' % (view, i) for i in positions))

    builtin('SetFocus(%d,%d,absolute)' % (view, first(start, count, read, rank(letter))))
