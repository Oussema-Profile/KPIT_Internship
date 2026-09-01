import sys
import os
from pathlib import Path

def resource_path(relative_path: str | Path) -> Path:
    """
    Resolves absolute path for bundled read-only application resources.
    Works for standard Python execution and PyInstaller sys._MEIPASS mode.
    """
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS)
    else:
        # Repository root directory (parent of src/)
        base_path = Path(__file__).resolve().parent.parent
    return base_path / relative_path

def get_user_cache_dir() -> Path:
    """
    Returns the persistent user-specific writable directory for runtime cache.
    Uses %LOCALAPPDATA%\\AutoTrace Analyzer\\cache on Windows.
    """
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        cache_dir = Path(local_appdata) / "AutoTrace Analyzer" / "cache"
    else:
        cache_dir = Path.home() / ".autotrace_analyzer" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir
