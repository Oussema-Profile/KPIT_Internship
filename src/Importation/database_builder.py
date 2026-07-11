from Importation.communication_models import CommunicationDatabase, Frame, Signal

class DatabaseBuilder:

    def __init__(self):
        self.database = CommunicationDatabase()

    # ==========================================================
    # Public API
    # ==========================================================

    def build_database(self, imported_data):

        rows = imported_data["rows"]
        protocol = imported_data["protocol"]

        self._build(rows, protocol)

        return self.database

    # ==========================================================
    # Unified Builder (NO CAN/LIN separation anymore)
    # ==========================================================

    def _build(self, rows, protocol: str):

        for row in rows:

            frame_id = row["Frame_ID"]

            # ------------------------------
            # Choose correct frame container
            # ------------------------------
            frame_dict = (
                self.database.can_frames
                if protocol == "CAN"
                else self.database.lin_frames
            )

            # ------------------------------
            # Create frame if not exists
            # ------------------------------
            if frame_id not in frame_dict:

                frame_dict[frame_id] = Frame(
                    frame_name=row["Frame_Name"],
                    frame_id=frame_id
                )

            # ------------------------------
            # Create signal
            # ------------------------------
            signal = Signal(
                signal_name=row["Signal_Name"],
                start_bit=row["Start_Bit"],
                signal_length=row["Signal_Length"],
                endianness=row.get("Endianness", ""),
                signedness=row.get("Signedness", ""),
                scaling_factor=row["Scaling_Factor"],
                offset=row["Offset"],
                unit=row["Unit"],
                description=row.get("Description", ""),
                multiplexed=row.get("Multiplexed", ""),
                multiplex_id=row.get("Multiplex_ID", "")
            )

            frame_dict[frame_id].signals.append(signal)