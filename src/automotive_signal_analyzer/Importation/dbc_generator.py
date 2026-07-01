from typing import List
from automotive_signal_analyzer.models import Frame, Signal


# -----------------------------
# Convert signal → DBC line
# -----------------------------
def build_signal_line(signal: Signal) -> str:
    """
    Example DBC signal line:
    SG_ Speed : 0|16@1+ (0.01,0) [0|250] "km/h" Vector__XXX
    """

    byte_order = 1 if signal.endianness.lower() == "intel" else 0
    sign = "+" if signal.signedness.lower() == "unsigned" else "-"

    start_bit = signal.start_bit
    length = signal.signal_length

    factor = signal.scaling_factor
    offset = signal.offset

    unit = signal.unit if signal.unit else ""

    return (
        f" SG_ {signal.signal_name} : "
        f"{start_bit}|{length}@{byte_order}{sign} "
        f"({factor},{offset}) "
        f"[0|0] "
        f"\"{unit}\" "
        f"Vector__XXX"
    )


# -----------------------------
# Convert frame → DBC message
# -----------------------------
def build_frame_block(frame: Frame) -> str:
    """
    Example:
    BO_ 256 VehicleSpeed: 8 Vector__XXX
    """

    can_id_int = int(frame.can_id, 16) if "0x" in frame.can_id else int(frame.can_id)

    lines = []

    # Frame header
    lines.append(
        f"BO_ {can_id_int} {frame.frame_name}: 8 Vector__XXX"
    )

    # Signals
    for sig in frame.signals:
        lines.append(build_signal_line(sig))

    return "\n".join(lines)


# -----------------------------
# Build full DBC file
# -----------------------------
def generate_dbc(frames: List[Frame]) -> str:
    """
    Generates full DBC content as string
    """

    dbc_lines = []

    # DBC header (required minimal format)
    dbc_lines.append("VERSION \"\"\n")
    dbc_lines.append("NS_ :")
    dbc_lines.append("BS_:\n")
    dbc_lines.append("BU_: Vector__XXX\n")

    # Frames
    for frame in frames:
        dbc_lines.append(build_frame_block(frame))
        dbc_lines.append("")  # spacing

    return "\n".join(dbc_lines)


# -----------------------------
# Save to file
# -----------------------------
def save_dbc(frames: List[Frame], output_path: str) -> None:
    dbc_content = generate_dbc(frames)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(dbc_content)
