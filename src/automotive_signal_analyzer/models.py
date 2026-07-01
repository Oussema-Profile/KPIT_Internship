from dataclasses import dataclass, field
from typing import List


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
    can_id: str

    signals: List[Signal] = field(default_factory=list)


@dataclass
class DecodedSignalPoint:
    timestamp: float
    value: float


@dataclass
class SignalSeries:
    signal_name: str
    unit: str = ""
    points: List[DecodedSignalPoint] = field(default_factory=list)
