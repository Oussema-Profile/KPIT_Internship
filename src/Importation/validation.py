from typing import Dict, Any
from Importation.communication_models import Schema


class ImporterValidator:

    # ==============================================================
    # Public API
    # ==============================================================
    def validate(self, imported_data: Dict[str, Any]) -> Dict[str, Any]:

        if not imported_data or "protocol" not in imported_data or "rows" not in imported_data:
            return {
                "type": "error",
                "errors": ["Invalid database data structure."]
            }

        protocol = imported_data["protocol"]
        rows = imported_data["rows"]

        if not rows:
            return {
                "type": "error",
                "errors": [f"No records found in imported {protocol} database."]
            }

        # Validate rows against protocol schema
        try:
            self._validate_rows(rows, protocol)
        except ValueError as e:
            return {
                "type": "error",
                "errors": [str(e)]
            }

        return imported_data

    # ==============================================================
    # Row validation
    # ==============================================================
    def _validate_rows(self, rows, protocol: str):
        required_columns = Schema.CAN if protocol.upper() == "CAN" else Schema.LIN

        for idx, row in enumerate(rows):
            missing = []
            for col in required_columns:
                if col in row:
                    continue
                # Alias fallbacks
                if col in ("CAN_ID", "Frame_ID") and ("CAN_ID" in row or "Frame_ID" in row or "CAN ID" in row or "Frame ID" in row):
                    continue
                if col in ("Unit", "Physical Units") and ("Unit" in row or "Physical Units" in row or "Units" in row):
                    continue
                missing.append(col)

            if missing:
                raise ValueError(
                    f"Row {idx + 1} is missing required columns for {protocol}: {missing}"
                )