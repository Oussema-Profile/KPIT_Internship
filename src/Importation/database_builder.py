import pandas as pd
from Importation.communication_models import (
    CommunicationDatabase,
    Signal,
    CANFrame,
    LINFrame
)


class DatabaseBuilder:

    def __init__(self):
        self.database = CommunicationDatabase()


    # ==========================================================
    # Public API
    # ==========================================================

    def build_database(self, imported_data):

        rows = imported_data["rows"]
        protocol = imported_data["protocol"]

        self._build(rows, protocol)

        return self.database


    # ==========================================================
    # Normalization Helpers
    # ==========================================================

    def _normalize_signedness(self, value):

        if value is None or pd.isna(value):
            return "unsigned"

        value_str = str(value).strip().lower()

        if value_str in ["", "none", "nan", "null"]:
            return "unsigned"

        if value_str in ["unsigned", "uint", "u", "false", "0"]:
            return "unsigned"

        if value_str in ["signed", "int", "s", "true", "1"]:
            return "signed"

        return "unsigned"

    def _normalize_endianness(self, value):

        if value is None or pd.isna(value):
            return "intel"

        value_str = str(value).strip().lower()

        if value_str in ["", "none", "nan", "null"]:
            return "intel"

        if value_str in [
            "little",
            "intel",
            "little_endian",
            "little endian",
            "0"
        ]:
            return "intel"

        if value_str in [
            "big",
            "motorola",
            "big_endian",
            "big endian",
            "1"
        ]:
            return "motorola"

        return "intel"

    def _safe_int(self, val, default=0):
        if val is None or pd.isna(val) or val == "":
            return default
        val_str = str(val).strip()
        if not val_str:
            return default
        clean_str = val_str.lower().rstrip('h').strip()
        try:
            if clean_str.startswith("0x"):
                return int(clean_str, 16)
            try:
                return int(float(clean_str))
            except ValueError:
                return int(clean_str, 16)
        except (ValueError, TypeError):
            return default

    def _safe_float(self, val, default=0.0):
        if val is None or pd.isna(val) or val == "":
            return default
        try:
            return float(str(val).strip())
        except (ValueError, TypeError):
            return default

    def _extract_frame_id(self, row, protocol: str = "CAN") -> int:
        keys = (
            ["CAN_ID", "Frame_ID", "CAN ID", "Frame ID", "ID", "can_id", "frame_id"]
            if protocol == "CAN"
            else ["Frame_ID", "CAN_ID", "Frame ID", "CAN ID", "ID", "frame_id", "can_id"]
        )
        for key in keys:
            if key in row and row[key] is not None and not pd.isna(row[key]) and str(row[key]).strip() != "":
                return self._safe_int(row[key], 0)
        return 0

    def _extract_frame_name(self, row, frame_id: int) -> str:
        keys = ["Frame_Name", "Frame Name", "Message_Name", "Message Name", "frame_name", "name"]
        for key in keys:
            if key in row and row[key] is not None and not pd.isna(row[key]) and str(row[key]).strip() != "":
                val = str(row[key]).strip()
                if val:
                    return val
        return f"Frame_{frame_id}"

    # ==========================================================
    # Unified Builder
    # ==========================================================

    def _build(self, rows, protocol: str):

        # Select database container
        if protocol == "CAN":
            frame_dict = self.database.can_frames
        elif protocol == "LIN":
            frame_dict = self.database.lin_frames
        else:
            raise ValueError(f"Unsupported protocol: {protocol}")

        for row in rows:
            frame_id = self._extract_frame_id(row, protocol=protocol)

            # Create frame only once
            if frame_id not in frame_dict:
                frame_name = self._extract_frame_name(row, frame_id)

                if protocol == "CAN":
                    dlc_val = row.get("DLC")
                    dlc = self._safe_int(dlc_val, 8) if dlc_val is not None and dlc_val != "" else None

                    frame_dict[frame_id] = CANFrame(
                        frame_name=frame_name,
                        can_id=frame_id,
                        dlc=dlc
                    )
                else:
                    frame_dict[frame_id] = LINFrame(
                        frame_name=frame_name,
                        lin_id=frame_id
                    )

            # Create signal
            unit_val = row.get("Unit") or row.get("Physical Units") or row.get("Units") or ""
            unit_str = "" if pd.isna(unit_val) else str(unit_val).strip()

            desc_val = row.get("Description", "")
            desc_str = "" if pd.isna(desc_val) else str(desc_val).strip()

            mux_val = row.get("Multiplexed", "")
            mux_str = "" if pd.isna(mux_val) else str(mux_val).strip()

            mux_id_val = row.get("Multiplex_ID", "")
            mux_id_str = "" if pd.isna(mux_id_val) else str(mux_id_val).strip()

            signal = Signal(
                signal_name=str(row.get("Signal_Name", "Unnamed_Signal")).strip(),
                start_bit=self._safe_int(row.get("Start_Bit"), 0),
                signal_length=self._safe_int(row.get("Signal_Length"), 8),
                endianness=self._normalize_endianness(row.get("Endianness", "")),
                signedness=self._normalize_signedness(row.get("Signedness", "")),
                scaling_factor=self._safe_float(row.get("Scaling_Factor"), 1.0),
                offset=self._safe_float(row.get("Offset"), 0.0),
                unit=unit_str,
                description=desc_str,
                multiplexed=mux_str,
                multiplex_id=mux_id_str
            )

            # Add signal to frame
            frame_dict[frame_id].signals.append(signal)