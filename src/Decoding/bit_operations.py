class BitOperations:
    """
    Low-level CAN/LIN bit extraction utilities.

    Handles:
        - Intel (Little Endian - DBC standard)
        - Motorola (Big Endian - DBC standard)
        - Signed/Unsigned interpretation

    Does NOT handle:
        - Scaling
        - Offset
        - Units
        - Enumerations
    """

    # ==========================================================
    # Public API
    # ==========================================================

    @staticmethod
    def extract(
            data: bytes,
            start_bit: int,
            signal_length: int,
            endianness: str,
            signedness: str
    ) -> int:
        if endianness == "intel":

            value = BitOperations._extract_intel(
                data,
                start_bit,
                signal_length
            )

        elif endianness == "motorola":

            value = BitOperations._extract_motorola(
                data,
                start_bit,
                signal_length
            )

        else:
            raise ValueError(
                f"Unsupported endianness {endianness}"
            )

        signedness = signedness.lower()

        if signedness in ["unsigned", "uint"]:
            signed = False

        elif signedness in ["signed", "int"]:
            signed = True

        else:
            raise ValueError(
                f"Unsupported signedness {signedness}"
            )
        return value

    # ==========================================================
    # Intel (Little Endian)
    # ==========================================================

    @staticmethod
    def _extract_intel(
            data: bytes,
            start_bit: int,
            length: int
    ) -> int:

        value = 0

        for i in range(length):
            bit_position = start_bit + i

            byte_index = bit_position // 8
            bit_index = bit_position % 8

            bit = (
                          data[byte_index]
                          >> bit_index
                  ) & 1

            value |= (
                    bit << i
            )

        return value

    # ==========================================================
    # Motorola (Big Endian - DBC standard)
    # ==========================================================

    @staticmethod
    def _extract_motorola(
            data: bytes,
            start_bit: int,
            length: int
    ) -> int:

        value = 0

        current_bit = start_bit

        for i in range(length):
            byte_index = current_bit // 8

            bit_index = current_bit % 8

            bit = (
                          data[byte_index]
                          >> bit_index
                  ) & 1

            value |= (
                    bit << (length - i - 1)
            )

            current_bit = (
                BitOperations._next_motorola_bit(
                    current_bit
                )
            )

        return value

    @staticmethod
    def _next_motorola_bit(bit):

        byte = bit // 8
        position = bit % 8

        # Move inside current byte
        if position > 0:
            return bit - 1

        # Move to next byte MSB
        return (byte + 1) * 8 + 7

    # ==========================================================
    # Signed conversion
    # ==========================================================

    @staticmethod
    def _to_signed(
            value: int,
            length: int
    ) -> int:

        sign_bit = 1 << (length - 1)

        if value & sign_bit:
            value -= (
                    1 << length
            )

        return value