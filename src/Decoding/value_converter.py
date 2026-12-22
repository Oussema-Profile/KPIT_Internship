class ValueConverter:
    """
    Converts raw decoded signal values into
    physical engineering values.

    Handles:
        - Scaling
        - Offset
        - Boolean values
        - Enumerations

    Does NOT handle:
        - Bit extraction
        - Endianness
        - Signed conversion
    """

    # ==========================================================
    # Scaling + Offset
    # ==========================================================

    @staticmethod
    def apply_scaling(
        raw_value: int,
        scaling_factor: float,
        offset: float
    ) -> float:
        """
        Apply physical conversion formula:

        Physical Value = Raw * Factor + Offset
        """

        return (
            raw_value * scaling_factor
            + offset
        )


    # ==========================================================
    # Boolean decoding
    # ==========================================================

    @staticmethod
    def decode_boolean(
        value: int
    ) -> bool:
        """
        Convert numeric value to boolean.

        Example:

        0 -> False
        1 -> True
        """

        return bool(value)

    # ==========================================================
    # Generic conversion
    # ==========================================================

    @staticmethod
    def convert(
        raw_value: int,
        scaling_factor: float,
        offset: float,
        value_type: str = "physical",
        enum_table: dict = None
    ):
        """
        Main conversion entry point.
        """

        # Enumeration

        if value_type == "enum":

            return ValueConverter.decode_enum(
                raw_value,
                enum_table
            )


        # Boolean

        if value_type == "bool":

            return ValueConverter.decode_boolean(
                raw_value
            )


        # Normal physical conversion

        return ValueConverter.apply_scaling(
            raw_value,
            scaling_factor,
            offset
        )


    # ==========================================================
    # Display formatting
    # ==========================================================

    _CLOSED_KEYWORDS = (
        "door", "tank", "cap", "window", "flap", "trunk", "hood",
        "gate", "valve", "lid", "lock", "latch", "hatch", "cover",
    )
    _ON_OFF_KEYWORDS = (
        "switch", "enable", "button", "light", "lamp", "ignition",
        "power", "relay", "pump", "fan", "heater", "ac", "brake", "btn",
    )
    _ACTIVE_KEYWORDS = (
        "status", "state", "flag", "active", "error", "warn", "fault",
        "alarm", "sensor", "valid", "present", "detected",
    )

    @staticmethod
    def format_signal_value(
        value,
        signal_name: str = "",
        unit: str = "",
        value_table: dict = None,
        signal_length: int = 0,
        raw_value: int = None,
        short_format: bool = False,
    ) -> str:
        """
        Format a decoded value for display.

        - Uses the database value table (DBC choices) when one is defined.
        - Single-bit signals are shown as Open/Closed, On/Off or
          Active/Inactive, chosen from keywords in the signal name.
        - Other values are shown with two decimals.

        short_format=True returns only the label (e.g. "Closed");
        otherwise the number is included (e.g. "0 (Closed)").
        """
        if value is None:
            return "\u2014"

        try:
            number = float(value)
        except (TypeError, ValueError):
            return str(value)

        is_binary = abs(number) < 1e-6 or abs(number - 1.0) < 1e-6
        integer = int(round(number))

        label = None
        if value_table:
            key = raw_value if raw_value is not None else integer
            label = value_table.get(key)

        if label is None and signal_length == 1 and is_binary:
            name = (signal_name or "").lower()
            on = integer == 1
            if any(k in name for k in ValueConverter._CLOSED_KEYWORDS):
                label = "Open" if on else "Closed"
            elif any(k in name for k in ValueConverter._ON_OFF_KEYWORDS):
                label = "On" if on else "Off"
            elif any(k in name for k in ValueConverter._ACTIVE_KEYWORDS):
                label = "Active" if on else "Inactive"

        if label is not None:
            return str(label) if short_format else f"{integer} ({label})"

        if signal_length == 1 and is_binary:
            return str(integer)

        text = f"{number:.2f}"
        if unit and not short_format:
            text += f" {unit}"
        return text

