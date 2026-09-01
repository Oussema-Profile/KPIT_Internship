import uuid
import time
from pathlib import Path
from Projects.project_cache import ProjectCache

class ProjectManager:
    """
    Manages the lifecycle of analysis projects (creation, updating, loading).
    """
    def __init__(self):
        self.cache = ProjectCache()
        self.current_project_id = None

    def get_recent_projects(self):
        """Returns a list of recent projects for the Welcome Page."""
        return self.cache.get_all_projects()

    def get_current_project(self):
        if self.current_project_id:
            return self.cache.get_project(self.current_project_id)
        return None

    def create_project(self, name):
        """Creates a new project"""
        project_id = str(uuid.uuid4())
        now = time.time()
        project_data = {
            "project_id": project_id,
            "project_name": name,
            "creation_date": now,
            "last_opened_date": now,
            "database_info": {},
            "trace_info": {}
        }
        self.cache.save_project(project_data)
        self.current_project_id = project_id
        return project_data

    def import_resource(self, file_path, resource_type, protocol=None):
        """
        Called when a user imports a new file.
        resource_type is 'database' or 'trace'
        """
        source_path = Path(file_path)
        if not source_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        current = self.get_current_project()
        
        # Determine if we should create a new project
        create_new = False
        if not current:
            create_new = True
        elif resource_type == 'database' and current.get("database_info", {}).get("cached_path"):
            create_new = True

        if create_new:
            project_name = source_path.stem
            current = self.create_project(project_name)

        # Copy to cache
        cached_path = self.cache.copy_file_to_cache(file_path, resource_type)
        if not cached_path:
            raise Exception("Failed to cache file.")

        info = {
            "original_name": source_path.name,
            "original_path": str(source_path.resolve()),
            "cached_path": cached_path,
            "protocol": protocol,
            "imported_at": time.time()
        }

        if resource_type == 'database':
            current["database_info"] = info
        elif resource_type == 'trace':
            current["trace_info"] = info

        current["last_opened_date"] = time.time()
        
        self.cache.save_project(current)
        self.current_project_id = current["project_id"]
        
        return current

    def open_project(self, project_id):
        """Marks a project as opened and sets it as current."""
        project = self.cache.get_project(project_id)
        if project:
            project["last_opened_date"] = time.time()
            self.cache.save_project(project)
            self.current_project_id = project_id
        return project

    def clear_current_project(self):
        self.current_project_id = None
