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