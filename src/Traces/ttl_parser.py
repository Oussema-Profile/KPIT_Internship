from Importation.communication_models import TraceFrame, TraceDatabase


class TTLParser:
    """
    Parser for text-based TTL trace files.
    """

    def parse(self, file_path):
        trace_database = TraceDatabase()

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
                if len(parts) < 4:
                    continue

                try:
                    timestamp = float(parts[0])

                    # Frame ID parsing (hex or decimal)
                    raw_id = parts[2].strip()
                    if raw_id.lower().startswith("0x"):
                        frame_id = int(raw_id, 16)
                    else:
                        try:
                            frame_id = int(raw_id)
                        except ValueError:
                            frame_id = int(raw_id, 16)

                    dlc = int(parts[3])

                    # Extract up to DLC payload bytes cleanly
                    data_bytes = []
                    for b in parts[4:4 + dlc]:
                        b_str = str(b).strip()
                        if b_str.lower().startswith("0x"):
                            data_bytes.append(int(b_str, 16))
                        else:
                            try:
                                data_bytes.append(int(b_str))
                            except ValueError:
                                data_bytes.append(int(b_str, 16))

                    data = bytes(data_bytes)

                    trace_frame = TraceFrame(
                        timestamp=timestamp,
                        frame_id=frame_id,
                        dlc=dlc,
                        data=data,
                        direction="Rx"
                    )

                    trace_database.add_frame(trace_frame)
                except (ValueError, IndexError):
                    # Skip malformed lines safely
                    continue

        return trace_database