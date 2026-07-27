from pathlib import Path
from Traces.blf_parser import BLFParser
from Traces.ttl_parser import TTLParser

class TraceImporter:
    _SUPPORTED_FORMATS = {
        ".blf": BLFParser,
        ".ttl": TTLParser,
        # ".asc": ASCParser,
    }

    # ==========================================================
    # Public API
    # ==========================================================

    def import_trace(self, file_path):
        path = Path(file_path)
        self._validate_file(path)
        parser = self._create_parser(path)
        return parser.parse(path)

    # ==========================================================
    # Parser Factory
    # ==========================================================

    def _create_parser(self, path: Path):
        extension = path.suffix.lower()
        parser_class = self._SUPPORTED_FORMATS.get(extension)
        if parser_class is None:
            supported_formats = ", ".join(
                self._SUPPORTED_FORMATS.keys()
            )
            raise ValueError(
                f"Unsupported trace format '{extension}'. "
                f"Supported formats: {supported_formats}"
            )

        return parser_class()

    # ==========================================================
    # File Validation
    # ==========================================================

    @staticmethod
    def _validate_file(path: Path):
        if not path.exists():
            raise FileNotFoundError(
                f"Trace file not found: {path}"
            )
        if not path.is_file():
            raise ValueError(
                f"Path is not a file: {path}"
            )