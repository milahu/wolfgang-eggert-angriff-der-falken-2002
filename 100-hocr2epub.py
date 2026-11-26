#!/usr/bin/env python3

import glob
import os
import re
import shutil
import subprocess
import sys
import zipfile
import shlex
from datetime import datetime
from pathlib import Path

from _shared import (
    load_config,
    get_page_num,
)


src = Path("090-ocr")

# write EPUB file
# dst = Path(Path(__file__).stem + ".epub")

# write unpacked EPUB files to workdir
dst = Path(".")


config = load_config()


if dst != Path(".") and dst.exists():
    print(f"error: output exists: {dst}")
    sys.exit(1)


# downscale to 300 dpi
# 600 dpi -> 300 dpi: 90 MB -> 60 MB
scale = 300 / config.scan_resolution


hocr_to_epub_fxl = "hocr-to-epub-fxl"

# TODO dont commit
if 1:
    hocr_to_epub_fxl = "/home/user/src/archive-hocr-tools/bin/hocr-to-epub-fxl"

args = [
    hocr_to_epub_fxl,
    "--output", str(dst),
]

if dst == Path("."):
    args.append("--output-unpacked")


def git_modified():
    return subprocess.check_output(
        ["git", "show", "-s", "--format=%cI", "HEAD"],
        text=True,
    ).strip()


def stat_modified(path):
    ts = Path(path).stat().st_mtime
    dt = datetime.fromtimestamp(ts).astimezone()
    return dt.isoformat(timespec="seconds")


doc_modified = max(
    git_modified(),
    stat_modified(src),
)


args += [
    "--scale", str(scale),
    "--image-format", "avif",
    "--text-format", "html",
    # TODO? move these config items to 000-config.py
    "--doc-modified", doc_modified,
    "--doc-title", "Angriff der Falken",
    "--doc-subtitle", "Die verschwiegene Rolle von Mossad und CIA bei den Anschlägen vom 11. September",
    # "--doc-subject", "",
    "--doc-date", "2002-05-01",
    "--doc-edition", "1",
    "--doc-extent", "244 pages",
    "--color-image-pages", "245,246",
    "--doc-author", "Wolfgang Eggert",
    "--doc-introducer", "Gerhard Wisnweski",
    # "--doc-contributor", "",
    # "--doc-translator", "",
    "--doc-publisher", "CHRONOS-MEDIEN-Vertrieb",
    "--doc-language", "de", # german
    # "--doc-language", "en", # english
    "--doc-isbn", "9783935845052",
    "--doc-cover-image", "075-level/245.tiff",
    "--canonical-url-base", "https://milahu.github.io/wolfgang-eggert-angriff-der-falken-2002/",
    "--doc-description", """
Am 11. September 2001 wurde eine entsetzte Welt Zeuge der blutigen Terrorflüge von New York und Washington.
Bis heute stehen Fragen nach dem Warum, dem Sinn, den Zielen dieses unsinnigen Massenmords im Raum.
Sie konnten nicht beantwortet werden.
Die Ergebnisse eines tausendköpfigen Ermittlerstabes in den USA sind dürftig.
Kritik wird laut.
Immer mehr Experten wenden ein, daß das FBI und mit ihm der internationale Polizeiapparat
von Anfang an viel zu einseitig in Richtung einer islamistischen Verschwörung ermittelt habe.
Professor Augusto Pradetto von der Bundeswehr-Hochschule Hamburg erklärte,
Bin Laden sei bestenfalls ein Bestandteil des Terror-Kommandos, aber kein wesentlicher.
Wie der ehemalige Minister und Bundesbeauftragte für Spionagekontrolle Andreas von Bülow,
sieht er die Welt der Geheimdienste als eigentlichen Finger am Abzug.

Das vorliegende Buch geht diesen ungewöhnlichen Gedanken nach.
Vor dem Hintergrund des World-Trade-Anschlages beleuchtet es mögliche Täter auf staatlicher wie auf wirtschaftlicher Ebene.
Es zeigt Motivationen, Fallen, Fallensteller.
Bis hinab zu Terroristen, die trotz ihres verwegenen Erscheinungsbildes
im Dienst geachteter Regierungen stehen und von diesen bezahlt werden.

Die Fragen lauten:
Wem nutzten die Selbstmordflüge wirklich?
Bedurfte es eines Anlasses für ein zuvor geplantes militarisches Engagement der USA in Afghanistan oder Israels in Nahost?
War für den 11. September eine geheimdienstliche Operation geplant,
die den Anlaß für eine spätere Intervention
und die Zustimmung der öffentlichen Meinung dafür sicherstellen sollte?
Gab es eine direkte Beteiligung verdeckter Strukturen im Regierungs-, Militär- und Geheimdienstapparat,
die die Verschärfung der innen- wie außenpolitischen Lage
für ihre extremistischen machtpolitischen Ziele nutzen wollen?
Die Antworten sind erschreckend.
""",
]


print(">", shlex.join(args + sys.argv[1:]) + f" {src}/*.hocr")


hocr_files = list(src.glob("*.hocr"))

hocr_files.sort()

subprocess.run(
    args + sys.argv[1:] + hocr_files,
    check=True,
)


if dst == Path("."):
    print("done ./index.xhtml")
    sys.exit(0)


print(f"done {dst}")


# extract the EPUB content files

# rm -rf $dst.unzip
unzip_dir = Path(str(dst) + ".unzip")
shutil.rmtree(unzip_dir, ignore_errors=True)
unzip_dir.mkdir()


# unzip -q ../$dst
with zipfile.ZipFile(dst) as z:
    z.extractall(unzip_dir)


print(f"done {unzip_dir}/index.html")
