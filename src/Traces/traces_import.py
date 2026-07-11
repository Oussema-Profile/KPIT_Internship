from pathlib import Path
from Traces.blf_parser import BLFParser
from Traces.ttl_parser import TTLParser

class TraceImporter:

    _SUPPORTED_FORMATS = {
        ".blf": BLFParser,
        ".ttl": TTLParser,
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
    # Private Helpers
    # ==========================================================
    def _create_parser(self, path: Path):
        """ Create the appropriate parser depending on the file extension. """
        extension = path.suffix.lower()
        parser_cls = self._SUPPORTED_FORMATS.get(extension)
        if parser_cls is None:
            supported = ", ".join(self._SUPPORTED_FORMATS.keys())
            raise ValueError(
                f"Unsupported trace format '{extension}'. "
                f"Supported formats: {supported}"
            )
        return parser_cls()

    @staticmethod
    def _validate_file(path: Path):
        """  Validate input file.  """

        if not path.exists():
            raise FileNotFoundError(path)

        if not path.is_file():
            raise ValueError(f"{path} is not a file.")