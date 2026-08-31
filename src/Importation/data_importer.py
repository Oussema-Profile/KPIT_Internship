import os
from pathlib import Path
from typing import Optional, Dict, Any, List
import pandas as pd
import cantools

from Importation.communication_models import Schema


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
        file_path: Optional[str] = None,
        protocol: Optional[str] = None,
    ) -> Dict[str, Any]:
        # Reset previous imports
        self.can_data = None
        self.lin_data = None

        target_file = file_path or can_file or lin_file
        if not target_file:
            return {"CAN": None, "LIN": None}

        # Determine protocol explicitly from GUI parameters
        if not protocol:
            protocol = "CAN" if can_file else ("LIN" if lin_file else "CAN")

        protocol = protocol.upper()
        if protocol not in ("CAN", "LIN"):
            raise ValueError(f"Invalid protocol: '{protocol}'. Must be 'CAN' or 'LIN'.")

        normalized = self._read_file(target_file, protocol=protocol)

        if protocol == "CAN":
            self.can_data = normalized
        else:
            self.lin_data = normalized

        return {
            "CAN": self.can_data,
            "LIN": self.lin_data
        }

    # ==============================================================
    # Generic Reader
    # ==============================================================
    def _read_file(self, filename: str, protocol: str) -> Dict[str, Any]:
        if not os.path.exists(filename):
            raise FileNotFoundError(f"File not found: {filename}")

        extension = Path(filename).suffix.lower()

        if extension in (".xlsx", ".xls"):
            return self._read_excel(filename, protocol=protocol)
        elif extension == ".dbc":
            return self._read_dbc(filename)
        elif extension == ".csv":
            return self._read_csv(filename, protocol=protocol)
        else:
            raise ValueError(
                f"Unsupported file format: '{extension}'. "
                f"For Excel database imports, supported formats are '.xlsx' and '.xls'."
            )

    # ==============================================================
    # Excel Reader (.xlsx ONLY)
    # ==============================================================
    def _read_excel(self, filename: str, protocol: str) -> Dict[str, Any]:
        # Read single sheet into DataFrame
        df = pd.read_excel(filename)

        if df is None or df.empty:
            raise ValueError(f"Excel file '{filename}' contains no data.")

        df = self._preprocess_dataframe(df, protocol)

        # Validate required columns for the selected protocol
        required_columns = Schema.CAN if protocol == "CAN" else Schema.LIN
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            raise ValueError(
                f"Invalid Excel structure for {protocol}. "
                f"Missing required columns: {missing}"
            )

        # Convert clean records
        rows = self._dataframe_to_records(df)

        return {
            "protocol": protocol,
            "rows": rows
        }

    # ==============================================================
    # CSV Reader
    # ==============================================================
    def _read_csv(self, filename: str, protocol: str) -> Dict[str, Any]:
        df = pd.read_csv(filename)
        if df is None or df.empty:
            raise ValueError(f"CSV file '{filename}' contains no data.")

        df = self._preprocess_dataframe(df, protocol)

        required_columns = Schema.CAN if protocol == "CAN" else Schema.LIN
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            raise ValueError(
                f"Invalid CSV structure for {protocol}. "
                f"Missing required columns: {missing}"
            )

        rows = self._dataframe_to_records(df)

        return {
            "protocol": protocol,
            "rows": rows
        }

    # ==============================================================
    # DBC Reader
    # ==============================================================
    def _read_dbc(self, filename: str) -> Dict[str, Any]:
        db = cantools.database.load_file(filename)
        rows = []
        for message in db.messages:
            for signal in message.signals:
                rows.append({
                    "Frame_Name": message.name,
                    "Frame_ID": message.frame_id,
                    "CAN_ID": message.frame_id,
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
                    "Physical Units": signal.unit or "",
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

        return {
            "protocol": "CAN",
            "rows": rows
        }

    def _preprocess_dataframe(self, df: pd.DataFrame, protocol: str) -> pd.DataFrame:
        df = df.copy()
        df.columns = [str(c).strip() for c in df.columns]

        rename_map = {}
        for col in list(df.columns):
            c_low = col.lower().replace(" ", "_")
            if c_low in ["frame_name", "message_name"] and col != "Frame_Name":
                rename_map[col] = "Frame_Name"
            elif c_low in ["signal_name"] and col != "Signal_Name":
                rename_map[col] = "Signal_Name"
            elif c_low in ["start_bit", "startbit"] and col != "Start_Bit":
                rename_map[col] = "Start_Bit"
            elif c_low in ["signal_length", "bit_length", "length"] and col != "Signal_Length":
                rename_map[col] = "Signal_Length"
            elif c_low in ["scaling_factor", "factor", "scale"] and col != "Scaling_Factor":
                rename_map[col] = "Scaling_Factor"
            elif c_low in ["offset"] and col != "Offset":
                rename_map[col] = "Offset"
            elif c_low in ["endianness", "byte_order"] and col != "Endianness":
                rename_map[col] = "Endianness"
            elif c_low in ["signedness"] and col != "Signedness":
                rename_map[col] = "Signedness"
            elif c_low in ["description", "comment"] and col != "Description":
                rename_map[col] = "Description"
            elif c_low in ["physical_units", "units"] and col != "Unit":
                rename_map[col] = "Unit"
            elif c_low in ["can_id", "canid"] and col != "CAN_ID":
                rename_map[col] = "CAN_ID"
            elif c_low in ["frame_id", "frameid"] and col != "Frame_ID":
                rename_map[col] = "Frame_ID"

        if rename_map:
            df.rename(columns=rename_map, inplace=True)

        if "CAN_ID" in df.columns and "Frame_ID" not in df.columns:
            df["Frame_ID"] = df["CAN_ID"]
        elif "Frame_ID" in df.columns and "CAN_ID" not in df.columns:
            df["CAN_ID"] = df["Frame_ID"]

        if "Unit" in df.columns and "Physical Units" not in df.columns:
            df["Physical Units"] = df["Unit"]
        elif "Physical Units" in df.columns and "Unit" not in df.columns:
            df["Unit"] = df["Physical Units"]

        frame_meta_cols = [
            c for c in df.columns
            if c in ["Frame_Name", "CAN_ID", "Frame_ID", "DLC", "ECU", "Publisher"]
        ]
        if frame_meta_cols:
            df[frame_meta_cols] = df[frame_meta_cols].ffill()

        return df

    # ==============================================================
    # DataFrame Helper
    # ==============================================================
    def _dataframe_to_records(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        records = []
        for raw_row in df.to_dict(orient="records"):
            row = {}
            for k, v in raw_row.items():
                if k is None or pd.isna(k):
                    continue
                k_clean = str(k).strip()
                if pd.isna(v) or v is None:
                    row[k_clean] = ""
                else:
                    row[k_clean] = v
            records.append(row)
        return records
