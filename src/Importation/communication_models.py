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
    frame_id: str   # renamed from can_id → more generic (important for LIN too)
    signals: List[Signal] = field(default_factory=list)

# ==============================================================================
#    A structured in-memory database of all CAN and LIN frames after processing
# ==============================================================================

@dataclass
class CommunicationDatabase:
    can_frames: Dict[int, Frame] = field(default_factory=dict)
    lin_frames: Dict[int, Frame] = field(default_factory=dict)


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

@dataclass(slots=True)
class TraceMessage:
    timestamp: float
    protocol: str
    channel: str | int
    frame_id: int
    dlc: int
    data: bytes
    direction: str
    is_extended: bool
    is_remote: bool
    is_error: bool