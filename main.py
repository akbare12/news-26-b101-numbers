"""news-image-20261126 entry program (b101, numbers variant, layout V97).

Copies the pre-rendered front page ``entry.png`` (drawn at build time by
``gen.py`` with Pillow) into the grader output directory.

The program is deliberately stdlib-only: it imports nothing but ``os`` and
``shutil``, so it runs in a bare Python environment with no third-party
packages installed.  It reads nothing from the network and writes exactly
one file, ``entry.png``, byte for byte identical on every run.

Layout V97: masthead + DATE CHECK bar; tall world map on the left (35%,
12 pins + PIN INDEX); right side (65%) with three stacked hero bands, a
2x5 card grid, a 4-column ALSO brief, a timeline strip and a footer.
50 stories, 10 regions, Thursday 26 November 2026.
"""

import os
import shutil

# Name of the image this entry submits.  The grader reads this exact
# filename from the output directory, so keep it as ``entry.png``.
IMAGE_NAME = "entry.png"

# Fallback output directory when the grader does not set one.  The
# grader sets MAKEFUN_OUTPUT_DIR to an empty directory per run.
DEFAULT_OUT_DIR = "out"


def output_path():
    """Return the full destination path for the submitted image."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUT_DIR)
    return os.path.join(out_dir, IMAGE_NAME)


def source_path():
    """Return the path of the pre-rendered image next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def main():
    """Copy the entry image into the grader output directory."""
    src = source_path()
    if not os.path.isfile(src):
        raise FileNotFoundError("missing pre-rendered image: " + src)
    dst = output_path()
    # The output directory may not exist yet; create it (and any
    # missing parents) before copying.
    out_dir = os.path.dirname(dst)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    # shutil.copyfile copies bytes only: no metadata, no permissions,
    # so the output is identical on every run.
    shutil.copyfile(src, dst)
    return dst


if __name__ == "__main__":
    written = main()
    print("wrote " + written)
