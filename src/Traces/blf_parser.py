import can

from Importation.communication_models import TraceMessage


class BLFParser:
    """
    Parser for Vector BLF trace files.
    """

    def parse(self, file_path):
        """
        Parse a BLF file and yield TraceMessage objects.
        """

        reader = can.BLFReader(str(file_path))

        for msg in reader:

            yield TraceMessage(
                timestamp=msg.timestamp,
                protocol="CAN",
                channel=msg.channel,
                frame_id=msg.arbitration_id,
                dlc=msg.dlc,
                data=bytes(msg.data),
                direction="Rx",          # Placeholder
                is_extended=msg.is_extended_id,
                is_remote=msg.is_remote_frame,
                is_error=msg.is_error_frame,
            )