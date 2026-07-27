import can

from Importation.communication_models import TraceFrame
from Importation.communication_models import TraceDatabase

class BLFParser:
    """
    BLF Parser using python-can internally.

    Responsibilities:
    - Read BLF files.
    - Convert python-can messages.
    - Build TraceDatabase.
    """


    def parse(self, file_path):

        trace_database = TraceDatabase()


        reader = can.BLFReader(file_path)


        for message in reader:


            trace_frame = TraceFrame(

                timestamp=message.timestamp,

                frame_id=message.arbitration_id,

                dlc=message.dlc,

                data=bytes(message.data),

                direction=self._get_direction(message)

            )


            trace_database.add_frame(trace_frame)


        return trace_database



    def _get_direction(self, message):

        """
        Convert python-can direction
        into project format.
        """

        if message.is_rx:

            return "Rx"

        return "Tx"