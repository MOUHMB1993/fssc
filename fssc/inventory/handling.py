"""Decide how each file will be processed in later phases (no file is opened here)."""

import os

_EXTRACTABLE = {".pdf", ".docx", ".xlsx", ".xlsm", ".pptx", ".vsdx", ".txt", ".csv"}
_NEEDS_CONVERSION = {".doc", ".xls", ".msg", ".vsd", ".odt", ".ods", ".ppt", ".rtf"}
_IMAGE = {".jpg", ".jpeg", ".jfif", ".png", ".gif", ".bmp", ".tif", ".tiff", ".heic"}
_UNSUPPORTED = {".mp4", ".avi", ".mov", ".rar", ".zip", ".7z", ".exe"}
_SYSTEM_NAMES = {"thumbs.db", "desktop.ini", ".ds_store"}

HANDLING_LABELS_FR = {
    "extractable": "Extraction directe",
    "needs_conversion": "Conversion nécessaire",
    "image": "Image (preuve visuelle)",
    "unsupported": "Non traité",
    "temp_or_system": "Fichier temporaire / système",
    "unknown": "Type inconnu",
}


def classify_handling(name: str) -> str:
    """Return the handling category for a file name."""
    if name.startswith("~$") or name.lower() in _SYSTEM_NAMES:
        return "temp_or_system"
    extension = os.path.splitext(name)[1].lower()
    if extension in _EXTRACTABLE:
        return "extractable"
    if extension in _NEEDS_CONVERSION:
        return "needs_conversion"
    if extension in _IMAGE:
        return "image"
    if extension in _UNSUPPORTED:
        return "unsupported"
    return "unknown"
