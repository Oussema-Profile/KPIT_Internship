from Importation.communication_models import (
    CommunicationDatabase,
    Signal,
    CANFrame,
    LINFrame
)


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
    # Normalization Helpers
    # ==========================================================

    def _normalize_signedness(self, value):

        if value is None:
            return ""

        value = str(value).strip().lower()

        if value in ["unsigned", "uint", "u", "false"]:
            return "unsigned"

        if value in ["signed", "int", "s", "true"]:
            return "signed"

        raise ValueError(
            f"Unsupported signedness format: {value}"
        )

    def _normalize_endianness(self, value):

        if value is None:
            return ""

        value = str(value).strip().lower()

        if value in [
            "little",
            "intel",
            "little_endian",
            "little endian"
        ]:
            return "intel"

        if value in [
            "big",
            "motorola",
            "big_endian",
            "big endian"
        ]:
            return "motorola"

        raise ValueError(
            f"Unsupported endianness format: {value}"
        )


    # ==========================================================
    # Unified Builder
    # ==========================================================

    def _build(self, rows, protocol: str):

        # Select database container
        if protocol == "CAN":

            frame_dict = self.database.can_frames

        elif protocol == "LIN":

            frame_dict = self.database.lin_frames

        else:
            raise ValueError(
                f"Unsupported protocol: {protocol}"
            )


        for row in rows:

            frame_id = row["Frame_ID"]


            # Create frame only once
            if frame_id not in frame_dict:

                if protocol == "CAN":

                    frame_dict[frame_id] = CANFrame(
                        frame_name=row["Frame_Name"],
                        can_id=frame_id,
                        dlc=row.get("DLC")
                    )

                else:

                    frame_dict[frame_id] = LINFrame(
                        frame_name=row["Frame_Name"],
                        lin_id=frame_id
                    )


            # Create signal
            signal = Signal(

                signal_name=row["Signal_Name"],

                start_bit=row["Start_Bit"],

                signal_length=row["Signal_Length"],

                endianness=self._normalize_endianness(
                    row.get("Endianness", "")
                ),

                signedness=self._normalize_signedness(
                    row.get("Signedness", "")
                ),

                scaling_factor=row["Scaling_Factor"],

                offset=row["Offset"],

                unit=row["Unit"],

                description=row.get("Description", ""),

                multiplexed=row.get("Multiplexed", ""),

                multiplex_id=row.get("Multiplex_ID", "")
            )


            # Add signal to frame
            frame_dict[frame_id].signals.append(signal)