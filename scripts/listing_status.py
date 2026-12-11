#!/usr/bin/env python
"""
A small script to show the status of listings translations
"""

import argparse
import shutil
from enum import IntEnum
from html import escape
from os import listdir, sep, walk
from os.path import dirname
from os.path import join as pjoin
from os.path import normpath, relpath, splitext

# --- SVG appearance knobs ---
SVG_FILL = "#6d4aff"  # completed listings
SVG_TRACK = "#3a3545"  # background track
SVG_TEXT = "#ffffff"  # labels
SVG_LABEL_W, SVG_BAR_W, SVG_NUM_W = 140, 420, 70
SVG_ROW_H, SVG_PAD = 24, 14


def render_svg(files, reference, path):
    """Renders the listings-completion bars as a static SVG."""
    rows = sorted(files.items(), key=lambda kv: -len(kv[1]))
    width = SVG_LABEL_W + SVG_BAR_W + SVG_NUM_W + SVG_PAD * 2
    height = SVG_PAD * 2 + SVG_ROW_H * len(rows)
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">',
        f'<rect width="100%" height="100%" fill="{SVG_TRACK}"/>',
    ]
    for i, (langvar, file_set) in enumerate(rows):
        y = SVG_PAD + i * SVG_ROW_H + 15  # baseline nudge for text
        ratio = min(len(file_set) / reference, 1.0)
        bar_w = int(ratio * SVG_BAR_W)
        parts += [
            f'<text x="{SVG_LABEL_W - 10}" y="{y}" text-anchor="end" '
            f'font-family="monospace" font-size="13" fill="{SVG_TEXT}">'
            f"{escape(langvar)}</text>",
            # track
            f'<rect x="{SVG_LABEL_W}" y="{y - 12}" width="{SVG_BAR_W}" '
            f'height="16" rx="4" fill="#1c1926"/>',
            # filled portion
            f'<rect x="{SVG_LABEL_W}" y="{y - 12}" width="{bar_w}" '
            f'height="16" rx="4" fill="{SVG_FILL}"/>',
            # "143/148" annotation
            f'<text x="{SVG_LABEL_W + SVG_BAR_W + 10}" y="{y}" '
            f'font-family="monospace" font-size="13" fill="{SVG_TEXT}">'
            f"{len(file_set)}/{reference}</text>",
        ]
    parts.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


ROOT_DIR = dirname(dirname(__file__))
DIRECTORY = pjoin(ROOT_DIR, "dynamic_listings")

SYMBOLS = {
    "block": "▇",
    "dbl_border": "═",
    "heavy_border": "━",
    "light_border": "─",
    "tee": "├",
    "vdots": "⁞",
}


class YIELD_TYPE(IntEnum):
    LANGVAR = 1
    FILE = 2


class LVAPath:
    """
    Language and Variant-agnostic path: a class that is hashable
    by its path, without considering its language and language variant
    """

    internal_path = None
    path_components: list[str] = []

    def __init__(self, path, filename):
        """
        Initialization of internal variables, by splitting and removing
        the first 2 components, and then joining the remaining
        """
        normalized_path = relpath(normpath(path), DIRECTORY)
        split_path = normalized_path.split(sep)
        self.path_components = split_path[2:]
        self.internal_path = pjoin(
            *self.path_components,
            splitext(filename)[0],
        )

    def __eq__(self, o):
        """
        Equality operator
        """
        return self.internal_path == o.internal_path

    def __hash__(self):
        """
        Hash operator, for set usage
        """
        return hash(self.internal_path)

    def __str__(self):
        """
        Simple toString operator
        """
        return str(self.internal_path)


def print_bar(language, max_lang_length, length, reference_max, terminal_size):
    """
    Prints a progress bar to show how many listings are complete
    """
    # Calculate the amount of blocks needed to get 100%
    bar_size = terminal_size.columns - (6 + max_lang_length)
    # Calculate the ratio between the length and the reference_max
    ratio = length / reference_max
    # The integer part of the bar, we don't really need the fractionary part
    int_part = int(ratio * bar_size)
    # Add 3 to max_lang_length to account for the square brackets [] + padding
    print(
        f"[{language}]".rjust(max_lang_length + 3, " "),
        SYMBOLS["block"] * int_part,
    )


def get_file_list() -> dict:
    """
    Returns a dictionary of files
    """
    languages: list = listdir(DIRECTORY)
    files: dict = {}
    for language in languages:
        variants = listdir(pjoin(DIRECTORY, language))
        for variant in variants:
            if variant == "default":
                langvar = language
            else:
                langvar = f"{language} + {variant}"
            files[langvar] = {
                LVAPath(d, item)
                for d, _, fn in walk(pjoin(DIRECTORY, language, variant))
                for item in fn
            }
    return files


def print_bars(files, reference, term_size):
    """
    Prints the bars section of the normal view
    """
    max_lang_length: int = len(max(files.keys(), key=len))
    print(term_size.columns * SYMBOLS["dbl_border"])
    print("Current Listings Status")
    print(term_size.columns * SYMBOLS["heavy_border"])
    for language, file_set in files.items():
        print_bar(
            language,
            max_lang_length,
            len(file_set),
            reference,
            term_size,
        )


def print_file_list(files, pseudocode_files, term_size):
    """
    Prints the list of missing files
    """
    for yield_type, var in get_missing_files(files, pseudocode_files):
        if yield_type == YIELD_TYPE.LANGVAR:
            print(term_size.columns * SYMBOLS["heavy_border"])
            print(f"Missing Listings: {var}")
            print(term_size.columns * SYMBOLS["light_border"])
        elif yield_type == YIELD_TYPE.FILE:
            print(var)
    print(term_size.columns * SYMBOLS["dbl_border"])


def get_missing_files(files, pseudocode_files):
    """
    Generator that gets the missing listings
    """
    for langvar, file_list in files.items():
        if langvar != "pseudocode":
            files_set = pseudocode_files - file_list
            if files_set:
                yield (YIELD_TYPE.LANGVAR, langvar)
                for fil in files_set:
                    yield (YIELD_TYPE.FILE, fil)


def main() -> None:
    """
    Simple script to visually check the status of listings porting
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-q",
        "--quiet",
        help="Just output the number of missing listings",
        action="store_true",
    )
    parser.add_argument(
        "--svg",
        metavar="PATH",
        help="Render the status bars to an SVG file and exit",
    )
    args = parser.parse_args()
    files: dict = get_file_list()
    reference = len(files["pseudocode"])
    term_size = shutil.get_terminal_size((80, 20))
    pseudocode_files: set = files["pseudocode"]
    if args.quiet:
        # Quiet mode enabled, just print the sum of missing listings
        print(
            sum(
                1
                for item, _ in get_missing_files(files, pseudocode_files)
                if item == YIELD_TYPE.FILE
            )
        )
    else:
        # Normal output
        print_bars(files, reference, term_size)
        print_file_list(files, pseudocode_files, term_size)
    # ----
    if args.svg:
        render_svg(files, len(files["pseudocode"]), args.svg)


if __name__ == "__main__":
    main()
