import re

from aiohttp import web
from server import PromptServer

from ._hime_paths import CHARACTERS_DIR, SCENES_DIR


PRESET_DIRS = {
    "character": CHARACTERS_DIR,
    "scene": SCENES_DIR,
}

DEFAULT_NAMES = {
    "character": "New_Character",
    "scene": "New_Scene",
}

INVALID_FILENAME_CHARACTERS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}


def sanitize_filename(filename, default_name):
    # Preset names are flat; users can organize saved files into subfolders.
    name = str(filename or default_name).strip().replace("\\", "/").split("/")[-1]

    if name.lower().endswith(".txt"):
        name = name[:-4]

    name = re.sub(r"\s+", "_", name)
    name = INVALID_FILENAME_CHARACTERS.sub("_", name)
    name = re.sub(r"_+", "_", name).strip(" ._")

    if not name:
        name = default_name

    if name.split(".", 1)[0].upper() in WINDOWS_RESERVED_NAMES:
        name = f"_{name}"

    name = name[:128].rstrip(" ._") or default_name
    return f"{name}.txt"


def save_preset(kind, filename, text):
    if kind not in PRESET_DIRS:
        raise ValueError("Invalid recipe type.")

    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"The assembled {kind} is empty. Nothing was saved.")

    preset_dir = PRESET_DIRS[kind]
    preset_dir.mkdir(parents=True, exist_ok=True)

    safe_name = sanitize_filename(filename, DEFAULT_NAMES[kind])
    stem = safe_name[:-4]
    counter = 0

    while True:
        candidate_name = safe_name if counter == 0 else f"{stem}_({counter}).txt"
        candidate = preset_dir / candidate_name

        try:
            with candidate.open("x", encoding="utf-8", newline="\n") as file:
                file.write(text.strip())
            return candidate
        except FileExistsError:
            counter += 1


@PromptServer.instance.routes.post("/himenodes/save-preset")
async def save_hime_preset(request):
    try:
        payload = await request.json()
    except Exception:
        return web.json_response(
            {"status": "error", "message": "Invalid JSON request."},
            status=400,
        )

    kind = str(payload.get("kind", "")).strip().lower()

    try:
        saved_path = save_preset(
            kind,
            payload.get("filename", DEFAULT_NAMES.get(kind, "New_Preset")),
            payload.get("text", ""),
        )
    except ValueError as error:
        return web.json_response(
            {"status": "error", "message": str(error)},
            status=400,
        )
    except OSError as error:
        return web.json_response(
            {"status": "error", "message": str(error)},
            status=500,
        )

    return web.json_response(
        {
            "status": "ok",
            "filename": saved_path.name,
        }
    )
