class BitOperations:
    """Low-level CAN/LIN bit extraction utilities.

    Handles:
        - Intel (Little Endian)
        - Motorola (Big Endian - DBC standard)
        - Signed/Unsigned interpretation
        - Safe payload bounds checking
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
        signedness: str,
    ) -> int:
        if not data or start_bit is None or signal_length is None or start_bit < 0 or signal_length <= 0:
            return 0

        endianness = (endianness or "intel").lower()

        if endianness == "intel":
            value = BitOperations._extract_intel(
                data, start_bit, signal_length
            )
        elif endianness == "motorola":
            value = BitOperations._extract_motorola(
                data, start_bit, signal_length
            )
        else:
            raise ValueError(f"Unsupported endianness {endianness}")

        signedness = (signedness or "unsigned").lower()

        if signedness in ["signed", "int"]:
            value = BitOperations._to_signed(value, signal_length)
        elif signedness not in ["unsigned", "uint"]:
            raise ValueError(f"Unsupported signedness {signedness}")

        return value

    # ==========================================================
    # Intel (Little Endian)
    # ==========================================================

    @staticmethod
    def _extract_intel(data: bytes, start_bit: int, length: int) -> int:
        value = 0
        payload_len = len(data)

        for i in range(length):
            bit_position = start_bit + i
            byte_index = bit_position // 8
            bit_index = bit_position % 8

            # Bounds Guard: Skip bits that lie beyond the payload received in the BLF
            if 0 <= byte_index < payload_len:
                bit = (data[byte_index] >> bit_index) & 1
                value |= bit << i

        return value

    # ==========================================================
    # Motorola (Big Endian - DBC standard)
    # ==========================================================

    @staticmethod
    def _extract_motorola(data: bytes, start_bit: int, length: int) -> int:
        value = 0
        current_bit = start_bit
        payload_len = len(data)

        for i in range(length):
            byte_index = current_bit // 8
            bit_index = current_bit % 8

            # Bounds Guard: Skip bits that lie beyond the payload received in the BLF
            if 0 <= byte_index < payload_len:
                bit = (data[byte_index] >> bit_index) & 1
                value |= bit << (length - i - 1)

            current_bit = BitOperations._next_motorola_bit(current_bit)

        return value

    @staticmethod
    def _next_motorola_bit(bit: int) -> int:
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
    def _to_signed(value: int, length: int) -> int:
        sign_bit = 1 << (length - 1)

        if value & sign_bit:
            value -= 1 << length

        return value