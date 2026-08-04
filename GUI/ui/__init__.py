import importlib.util
from pathlib import Path


def _load_class(file_name, module_name, class_name):
    module_path = Path(__file__).resolve().parent / file_name
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)


# Dynamically load the layout subclasses from the disk files
LeftPanel = _load_class("panels/Left Panel.py", "gui_left_panel", "LeftPanel")
WorkspacePanel = _load_class("panels/workspace.py", "gui_workspace", "WorkspacePanel")
RightPanel = _load_class("panels/Right Panel.py", "gui_right_panel", "RightPanel")
BottomPanel = _load_class("panels/Bottom Panel.py", "gui_bottom_panel", "BottomPanel")

# Unify exposed symbols for the GUI package namespace
__all__ = ["LeftPanel", "WorkspacePanel", "RightPanel", "BottomPanel"]