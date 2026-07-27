from Decoding.bit_operations import BitOperations
from Decoding.value_converter import ValueConverter
from Importation.communication_models import (
    Signal,
    TraceFrame,
    DecodedSignalPoint
)


class SignalDecoder:
    """
    Decode one signal from one trace frame.

    Responsibilities:
        - Extract bits
        - Convert raw value
        - Apply scaling
        - Produce decoded point
    """


    # ==========================================================
    # Public API
    # ==========================================================

    @staticmethod
    def decode(
        trace_frame: TraceFrame,
        signal: Signal
    ) -> DecodedSignalPoint:
        """
        Decode one signal.

        Input:
            TraceFrame
            Signal definition

        Output:
            DecodedSignalPoint
        """


        # ------------------------------------------------------
        # Step 1:
        # Extract raw bits
        # ------------------------------------------------------

        raw_value = BitOperations.extract(
            data=trace_frame.data,
            start_bit=signal.start_bit,
            signal_length=signal.signal_length,
            endianness=signal.endianness,
            signedness=signal.signedness
        )


        # ------------------------------------------------------
        # Step 2:
        # Convert raw value
        # ------------------------------------------------------

        physical_value = ValueConverter.convert(
            raw_value=raw_value,
            scaling_factor=signal.scaling_factor,
            offset=signal.offset
        )


        # ------------------------------------------------------
        # Step 3:
        # Create decoded result
        # ------------------------------------------------------

        return DecodedSignalPoint(
            timestamp=trace_frame.timestamp,
            frame_id=trace_frame.frame_id,
            signal_name=signal.signal_name,
            raw_value=raw_value,
            physical_value=physical_value,
            unit=signal.unit
        )