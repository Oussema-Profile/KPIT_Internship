from Importation.communication_models import TraceMessage


class TTLParser:
    """
    Parser for text-based TTL trace files.
    """

    def parse(self, file_path):

        with open(file_path, "r", encoding="utf-8") as file:

            for line in file:

                line = line.strip()

                if not line:
                    continue

                if line.startswith("#"):
                    continue

                if line.startswith("Timestamp"):
                    continue

                parts = line.split()
                timestamp = float(parts[0])
                bus = parts[1]
                frame_id = int(parts[2], 16)
                dlc = int(parts[3])
                data = bytes(int(x, 16) for x in parts[4:4 + dlc])

                yield TraceMessage(
                    timestamp=timestamp,
                    protocol="CAN",
                    channel=bus,
                    frame_id=frame_id,
                    dlc=dlc,
                    data=data,
                    direction="Rx",
                    is_extended=False,
                    is_remote=False,
                    is_error=False,
                )