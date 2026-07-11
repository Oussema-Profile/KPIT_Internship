from typing import Dict, Any
from Importation.communication_models import Schema


class ImporterValidator:

    # ==============================================================
    # Public API
    # ==============================================================

    def validate(self, imported_data: Dict[str, Any]) -> Dict[str, Any]:

        # NOW ONLY TWO KEYS EXIST: protocol + rows
        protocol = imported_data["protocol"]
        rows = imported_data["rows"]

        # ------------------------------
        # DBC (skip validation or extend later)
        # ------------------------------
        if protocol == "dbc":
            return imported_data

        # ------------------------------
        # CAN / LIN validation
        # ------------------------------
        self._validate_rows(rows, protocol)

        return imported_data

    # ==============================================================
    # Row validation (normalized format)
    # ==============================================================

    def _validate_rows(self, rows, protocol: str):

        required_columns = Schema.CAN if protocol == "CAN" else Schema.LIN

        for idx, row in enumerate(rows):

            missing = [
                col for col in required_columns
                if col not in row
            ]

            if missing:
                raise ValueError(
                    f"[Row {idx}] Missing required columns for {protocol}: {missing}"
                )