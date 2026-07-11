import os
from pathlib import Path
from typing import Optional, Dict, Any
import pandas as pd
import cantools

class DataImporter:

    def __init__(self):
        self.can_data = None
        self.lin_data = None

    # ==============================================================
    # Public API
    # ==============================================================
    def import_database(
        self,
        can_file: Optional[str] = None,
        lin_file: Optional[str] = None,
    ):
        # Reset previous imports
        self.can_data = None
        self.lin_data = None
        if can_file:
            self.can_data = self._normalize_data(
                self._read_file(can_file),
                protocol="CAN"
            )
        if lin_file:
            self.lin_data = self._normalize_data(
                self._read_file(lin_file),
                protocol="LIN"
            )
        return {
            "CAN": self.can_data,
            "LIN": self.lin_data
        }
    # ==============================================================
    # Generic Reader
    # ==============================================================

    def _read_file(self, filename: str):

        if not os.path.exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")
        extension = Path(filename).suffix.lower()
        if extension == ".xlsx":
            return self._read_excel(filename)
        elif extension == ".csv":
            return self._read_csv(filename)
        elif extension == ".dbc":
            return self._read_dbc(filename)
        raise ValueError(f"Unsupported file format: {extension}")

    # ==============================================================
    # Excel Reader
    # ==============================================================

    def _read_excel(self, filename: str):

        excel = pd.ExcelFile(filename)
        sheets = {}
        for sheet in excel.sheet_names:
            sheets[sheet] = pd.read_excel(filename, sheet_name=sheet)
        return {
            "type": "excel",
            "data": sheets
        }

    # ==============================================================
    # CSV Reader
    # ==============================================================
    def _read_csv(self, filename: str):
        return {
            "type": "csv",
            "data": pd.read_csv(filename)
        }

    # ==============================================================
    # DBC Reader
    # ==============================================================
    def _read_dbc(self, filename: str):
        return {
            "type": "dbc",
            "data": cantools.database.load_file(filename)
        }

    # ==============================================================
    # Normalization Layer
    # ==============================================================

    def _normalize_data(self, imported_data: Dict[str, Any], protocol: str):
        data_type = imported_data["type"]
        data = imported_data["data"]
        rows = []

        # ----------------------------------------------------------
        # Excel
        # ----------------------------------------------------------
        if data_type == "excel":

            for dataframe in data.values():
                for row in dataframe.to_dict(orient="records"):
                    self._normalize_row(row, protocol)
                    rows.append(row)

        # ----------------------------------------------------------
        # CSV
        # ----------------------------------------------------------
        elif data_type == "csv":
            for row in data.to_dict(orient="records"):
                self._normalize_row(row, protocol)
                rows.append(row)

        # ----------------------------------------------------------
        # DBC
        # ----------------------------------------------------------

        elif data_type == "dbc":
            for message in data.messages:
                for signal in message.signals:
                    rows.append({
                        "Frame_Name": message.name,
                        "Frame_ID": message.frame_id,
                        "Signal_Name": signal.name,
                        "Start_Bit": signal.start,
                        "Signal_Length": signal.length,
                        "Endianness": (
                            "Intel"
                            if signal.byte_order == "little_endian"
                            else "Motorola"
                        ),
                        "Signedness": (
                            "Signed"
                            if signal.is_signed
                            else "Unsigned"
                        ),
                        "Scaling_Factor": signal.scale,
                        "Offset": signal.offset,
                        "Unit": signal.unit or "",
                        "Description": signal.comment or "",
                        "Multiplexed": (
                            "Yes"
                            if signal.is_multiplexer
                            else "No"
                        ),
                        "Multiplex_ID": (
                            signal.multiplexer_ids
                            if signal.multiplexer_ids
                            else ""
                        )
                    })
        else:
            raise ValueError(f"Unsupported imported type: {data_type}")
        return {
            "protocol": protocol,
            "rows": rows
        }
    # ==============================================================
    # Normalize One Row
    # ==============================================================
    def _normalize_row(self, row: Dict[str, Any], protocol: str):
        if protocol == "CAN":
            if "CAN_ID" in row:
                row["Frame_ID"] = row.pop("CAN_ID")
        elif protocol == "LIN":
            if "LIN_ID" in row:
                row["Frame_ID"] = row.pop("LIN_ID")