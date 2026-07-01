import os
from typing import Optional
import pandas as pd

from automotive_signal_analyzer.models import Frame, Signal

class AutomotiveCommunicationDatabaseImporter:
    def __init__(self):
        self.can_dataframe = pd.DataFrame()
        self.lin_dataframe = pd.DataFrame()

    def import_database(
        self,
        workbook: Optional[str] = None,
        can_file: Optional[str] = None,
        lin_file: Optional[str] = None,
    ):
        if workbook is not None:
            self._load_workbook(workbook)
        else:
            if can_file is not None:
                self._load_can_file(can_file)

            if lin_file is not None:
                self._load_lin_file(lin_file)

        return self.can_dataframe, self.lin_dataframe

    def _load_workbook(self, workbook: str):
        if not os.path.exists(workbook):
            raise FileNotFoundError(f"Workbook not found: {workbook}")
        excel = pd.ExcelFile(workbook)
        available_sheets = excel.sheet_names

        # --------------------------
        # CAN Sheet
        # --------------------------
        can_sheet = next((name for name in available_sheets if "can" in name.lower()), None)
        if can_sheet is not None:
            self.can_dataframe = pd.read_excel(
                workbook,
                sheet_name=can_sheet
            )
        # --------------------------
        # LIN Sheet
        # --------------------------
        lin_sheet = next((name for name in available_sheets if "lin" in name.lower()), None)
        if lin_sheet is not None:
            self.lin_dataframe = pd.read_excel(
                workbook,
                sheet_name=lin_sheet
            )

    def _load_can_file(self, filename: str):
        """Load a dedicated CAN Excel file."""
        if not os.path.exists(filename):
            raise FileNotFoundError(f"CAN file not found: {filename}")

        self.can_dataframe = pd.read_excel(filename)

    def _load_lin_file(self, filename: str):
        """ Load a dedicated LIN Excel file."""
        if not os.path.exists(filename):
            raise FileNotFoundError(f"LIN file not found: {filename}")

        self.lin_dataframe = pd.read_excel(filename)


def _to_int(value, default=0):
    if pd.isna(value):
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _to_float(value, default=0.0):
    if pd.isna(value):
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_text(value, default=""):
    if pd.isna(value):
        return default
    return str(value)


def load_excel(workbook_path: str):
    """Load CAN frame/signal records from an Excel workbook into model objects."""
    importer = AutomotiveCommunicationDatabaseImporter()
    can_df, _ = importer.import_database(workbook=workbook_path)

    if can_df.empty:
        return []

    frames_by_name = {}
    for _, row in can_df.iterrows():
        frame_name = _to_text(row.get("Frame_Name"), "UnknownFrame")
        can_id = _to_text(row.get("CAN_ID"), "0x000")

        frame = frames_by_name.get(frame_name)
        if frame is None:
            frame = Frame(frame_name=frame_name, can_id=can_id)
            frames_by_name[frame_name] = frame

        frame.signals.append(
            Signal(
                signal_name=_to_text(row.get("Signal_Name"), "UnnamedSignal"),
                start_bit=_to_int(row.get("Start_Bit")),
                signal_length=_to_int(row.get("Signal_Length")),
                endianness=_to_text(row.get("Endianness"), "Intel"),
                signedness=_to_text(row.get("Signedness"), "unsigned"),
                scaling_factor=_to_float(row.get("Scaling_Factor"), 1.0),
                offset=_to_float(row.get("Offset"), 0.0),
                unit=_to_text(row.get("Unit"), ""),
                description=_to_text(row.get("Description"), ""),
                multiplexed=_to_text(row.get("Multiplexed"), ""),
                multiplex_id=_to_text(row.get("Multiplex_ID"), ""),
            )
        )
    return list(frames_by_name.values())

