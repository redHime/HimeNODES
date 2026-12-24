import importlib
import pkgutil
import traceback
from pathlib import Path


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

PACKAGE_DIR = Path(__file__).resolve().parent

# Import every public Python module in the package.
# A broken module or a clashing node name is skipped with a warning,
# so one problem never stops the other HimeNODES from loading.
for module_info in sorted(pkgutil.iter_modules([str(PACKAGE_DIR)]), key=lambda item: item.name):
    if module_info.name.startswith("_"):
        continue

    try:
        module = importlib.import_module(f"{__name__}.{module_info.name}")
    except Exception:
        print(f"[HimeNODES] Skipping '{module_info.name}': it could not be loaded.")
        traceback.print_exc()
        continue

    display_names = getattr(module, "NODE_DISPLAY_NAME_MAPPINGS", {})

    for node_name, node_class in getattr(module, "NODE_CLASS_MAPPINGS", {}).items():
        if node_name in NODE_CLASS_MAPPINGS:
            print(
                f"[HimeNODES] Skipping node '{node_name}' from '{module_info.name}': "
                "another HimeNODES node already uses this name. "
                "Rename the options file that creates it."
            )
            continue

        NODE_CLASS_MAPPINGS[node_name] = node_class
        if node_name in display_names:
            NODE_DISPLAY_NAME_MAPPINGS[node_name] = display_names[node_name]


WEB_DIRECTORY = "./web"

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
]
