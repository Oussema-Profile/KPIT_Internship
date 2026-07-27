from dataclasses import dataclass, field
from typing import List, Dict

# ==============================================================
                        # Core Data Models
# ==============================================================

@dataclass
class Signal:
    signal_name: str
    start_bit: int
    signal_length: int
    endianness: str
    signedness: str
    scaling_factor: float
    offset: float
    unit: str
    description: str = ""
    multiplexed: str = ""
    multiplex_id: str = ""


@dataclass
class Frame:

    frame_name: str

    signals: List[Signal] = field(
        default_factory=list,
        kw_only=True
    )


# ==============================================================
                            # CAN Frame
# ==============================================================

@dataclass
class CANFrame(Frame):

    can_id: int
    dlc: int | None = None
    is_extended: bool = False


# ==============================================================
                            # LIN Frame
# ==============================================================

@dataclass
class LINFrame(Frame):

    lin_id: int
    checksum_type: str = ""
    publisher: str = ""


# ==============================================================================
# A structured in-memory database of all CAN and LIN frames after processing
# ==============================================================================

@dataclass
class CommunicationDatabase:

    can_frames: Dict[int, CANFrame] = field(
        default_factory=dict
    )

    lin_frames: Dict[int, LINFrame] = field(
        default_factory=dict
    )


# ==============================================================
                    # Validation Schemas
# ==============================================================

class Schema:
    """
    Central definition of required columns per protocol.
    """

    CAN = [
        "Frame_Name",
        "Frame_ID",
        "Signal_Name",
        "Start_Bit",
        "Signal_Length",
        "Endianness",
        "Signedness",
        "Scaling_Factor",   
        "Offset",
        "Unit",
    ]

    LIN = [
        "Frame_Name",
        "Frame_ID",
        "Signal_Name",
        "Start_Bit",
        "Signal_Length",
        "Scaling_Factor",
        "Offset",
        "Unit",
    ]


# ==============================================================
                        # Trace Models
# ==============================================================

@dataclass
class TraceFrame:
    """
    Represents one CAN frame extracted from a trace file.
    """

    timestamp: float
    frame_id: int
    dlc: int
    data: bytes
    direction: str


class TraceDatabase:

    def __init__(self):

        self.frames = []

        self.frames_by_id = {}


    def add_frame(self, frame):

        self.frames.append(frame)

        if frame.frame_id not in self.frames_by_id:
            self.frames_by_id[frame.frame_id] = []

        self.frames_by_id[frame.frame_id].append(frame)


    def get_frames_by_id(self, frame_id):

        return self.frames_by_id.get(frame_id, [])


    def get_all_frames(self):

        return self.frames


    def get_frame_count(self):

        return len(self.frames)


# ==============================================================
                        # Decoded Models
# ==============================================================

@dataclass
class DecodedSignalPoint:
    timestamp: float
    frame_id: int
    signal_name: str
    raw_value: int
    physical_value: float | str | bool
    unit: str


@dataclass
class SignalSeries:
    signal_name: str
    unit: str
    samples: List[DecodedSignalPoint] = field(default_factory=list)


@dataclass
class DecodedDatabase:

    signal_series: Dict[str, SignalSeries] = field(
        default_factory=dict
    )


    def get_signal(self, frame, signal):

        key = (
            f"{frame.can_id}.{signal.signal_name}"
        )

        return self.signal_series.get(key)