"""Lecture seule de la feuille Palettes, sans exécution des macros."""

import posixpath
from decimal import Decimal
from xml.etree import ElementTree as xml
from zipfile import BadZipFile, ZipFile

from .domain import read_palettes

COLUMNS = ("id", "truck", "kg", "m3", "rank", "stop", "loaded")
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def worksheet(archive):
    """Résout le nom de la feuille même après un changement d'ordre."""
    book = xml.fromstring(archive.read("xl/workbook.xml"))
    tab = book.find(".//{*}sheet[@name='Palettes']")
    if tab is None:
        raise ValueError("Feuille Palettes absente")
    links = xml.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    for link in links:
        if link.get("Id") == tab.get(REL + "id"):
            target = posixpath.join("xl", link.attrib["Target"])
            return xml.fromstring(
                archive.read(posixpath.normpath(target).lstrip("/"))
            )
    raise ValueError("Feuille Palettes inaccessible")


def strings(archive):
    """Charge le dictionnaire Excel des chaînes partagées."""
    path = "xl/sharedStrings.xml"
    if path not in archive.namelist():
        return []
    root = xml.fromstring(archive.read(path))
    return [cell_text(el) for el in root.findall("{*}si")]


def cell_text(container):
    """Lit le texte brut et riche sans les annotations phonétiques."""
    return "".join(
        node.text or ""
        for path in ("{*}t", "{*}r/{*}t")
        for node in container.findall(path)
    )


def excel_number(raw):
    """Formate un nombre Excel sans bruit binaire de virgule flottante."""
    number = Decimal(raw)
    if not number.is_finite():
        return raw
    if number == number.to_integral() and abs(number) < 1e16:
        return str(int(number))
    return format(float(number), ".15g")


def value(cell, texts):
    """Refuse les formules dont le résultat en cache peut être périmé."""
    kind = cell.get("t", "n")
    raw = cell.findtext("{*}v", "")
    if cell.find("{*}f") is not None or kind == "e":
        raise ValueError(f"{cell.get('r')} : formule ou erreur Excel refusée")
    if kind == "inlineStr":
        text = cell.find("{*}is")
        return cell_text(text) if text is not None else ""
    if kind == "s":
        if not (raw.isascii() and raw.isdigit()):
            raise ValueError(f"Texte invalide en {cell.get('r')}")
        idx = int(raw)
        if not 0 <= idx < len(texts):
            raise ValueError(f"Texte absent en {cell.get('r')}")
        return texts[idx]
    if kind == "n" and raw:
        return excel_number(raw)
    return raw


def records(sheet, texts):
    """Ignore les lignes vides et conserve la ligne Excel pour les erreurs."""
    for row in sheet.findall(".//{*}sheetData/{*}row"):
        line = int(row.attrib["r"])
        if line < 6:
            continue
        addresses = {f"{col}{line}" for col in "BCDEFGH"}
        cells = {
            c.get("r"): value(c, texts)
            for c in row.findall("{*}c")
            if c.get("r") in addresses
        }
        values = [cells.get(f"{col}{line}", "") for col in "BCDEFGH"]
        if any(values):
            yield line, dict(zip(COLUMNS, values, strict=True))


def read_excel(path, cfg):
    """Transmet les lignes enregistrées au validateur commun CSV et Excel."""
    try:
        with ZipFile(path) as archive:
            rows = records(worksheet(archive), strings(archive))
            return read_palettes(rows, cfg, str(path))
    except (
        BadZipFile,
        OSError,
        KeyError,
        xml.ParseError,
        ArithmeticError,
    ) as exc:
        raise ValueError(f"Classeur Excel illisible — {path}") from exc
