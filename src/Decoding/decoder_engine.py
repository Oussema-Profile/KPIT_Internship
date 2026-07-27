from Decoding.signal_decoder import SignalDecoder

from Importation.communication_models import (
    CommunicationDatabase,
    TraceDatabase,
    DecodedDatabase,
    SignalSeries
)

class DecoderEngine:
    """
    Main decoding controller.

    Responsibilities:
        - Match trace frames with database frames
        - Decode all signals
        - Store decoded results
    """


    def __init__(self):

        self.decoded_database = DecodedDatabase()


    # ==========================================================
    # Public API
    # ==========================================================

    def decode(
        self,
        trace_database: TraceDatabase,
        communication_database: CommunicationDatabase
    ) -> DecodedDatabase:
        """
        Decode complete trace database.
        """

        for trace_frame in trace_database.get_all_frames():


            # ----------------------------------------------
            # Find matching CAN frame
            # ----------------------------------------------

            frame_definition = (
                communication_database.can_frames
                .get(trace_frame.frame_id)
            )


            if frame_definition is None:

                # Unknown frame
                continue

            # ----------------------------------------------
            # Decode every signal
            # ----------------------------------------------

            for signal in frame_definition.signals:


                decoded_point = SignalDecoder.decode(
                    trace_frame,
                    signal
                )


                self._store_point(
                    decoded_point
                )

        return self.decoded_database

    # ==========================================================
    # Storage
    # ==========================================================

    def _store_point(self, point):

        key = f"{point.frame_id}.{point.signal_name}"

        # Create signal series if it does not exist
        if key not in self.decoded_database.signal_series:
            self.decoded_database.signal_series[key] = SignalSeries(
                signal_name=point.signal_name,
                unit=point.unit
            )

        # Add decoded sample
        self.decoded_database.signal_series[key].samples.append(point)