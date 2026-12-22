import os
import json
import shutil
import time
from pathlib import Path
from resource_utils import get_user_cache_dir

class ProjectCache:
    """
    Manages the file system cache for projects.
    Handles copying imported files (databases, traces) into a stable directory structure
    and persists project metadata to projects.json.
    """
    def __init__(self, base_dir=None):
        if base_dir is None:
            self.base_dir = get_user_cache_dir()
        else:
            self.base_dir = Path(base_dir)
        self.projects_file = self.base_dir / "projects.json"
        self.db_dir = self.base_dir / "databases"
        self.trace_dir = self.base_dir / "traces"

        # Ensure directories exist
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.trace_dir.mkdir(parents=True, exist_ok=True)

        if not self.projects_file.exists():
            self._save_projects({})

    def _load_projects(self):
        try:
            if not self.projects_file.exists():
                return {}
            with open(self.projects_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[ProjectCache] Failed to load projects.json: {e}")
            return {}

    def _save_projects(self, projects):
        try:
            with open(self.projects_file, "w", encoding="utf-8") as f:
                json.dump(projects, f, indent=4)
        except Exception as e:
            print(f"[ProjectCache] Failed to save projects.json: {e}")

    def get_all_projects(self):
        """Returns all projects sorted by last_opened date (descending)"""
        projects_dict = self._load_projects()
        projects = list(projects_dict.values())
        projects.sort(key=lambda x: x.get("last_opened_date", 0), reverse=True)
        return projects

    def get_project(self, project_id):
        return self._load_projects().get(project_id)

    def save_project(self, project_data):
        projects = self._load_projects()
        projects[project_data["project_id"]] = project_data
        self._save_projects(projects)

    def copy_file_to_cache(self, source_path, target_type):
        """
        Copies a file to the cache directory avoiding duplicates by name/size.
        target_type: 'database' or 'trace'
        Returns the absolute path to the cached file.
        """
        if not source_path or not os.path.exists(source_path):
            return None

        src_path = Path(source_path)
        dest_dir = self.db_dir if target_type == 'database' else self.trace_dir

        file_size = src_path.stat().st_size
        stable_name = f"{file_size}_{src_path.name}"
        dest_path = dest_dir / stable_name

        if not dest_path.exists():
            try:
                shutil.copy2(src_path, dest_path)
            except Exception as e:
                print(f"[ProjectCache] Failed to copy file to cache: {e}")
                return None
        
        return str(dest_path.resolve())

    def clear_all_projects(self):
        """Removes every saved project entry (cached files are kept)."""
        self._save_projects({})
