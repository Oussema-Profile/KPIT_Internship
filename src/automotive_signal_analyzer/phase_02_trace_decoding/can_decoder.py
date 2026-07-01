import cantools
from typing import Dict, Any, List


class CANDecoder:
    """
    CAN decoding engine using cantools + generated DBC
    """

    def __init__(self, dbc_path: str):
        self.db = cantools.database.load_file(dbc_path)

    # -----------------------------------
    # Decode single CAN frame
    # -----------------------------------
    def decode_frame(self, can_id: int, data: bytes) -> Dict[str, Any]:
        """
        Decode a single CAN frame into physical signals
        """

        try:
            decoded = self.db.decode_message(can_id, data)
            return decoded

        except KeyError:
            # Unknown CAN ID
            return {"error": f"Unknown CAN ID: {hex(can_id)}"}

        except Exception as e:
            return {"error": str(e)}

    # -----------------------------------
    # Decode multiple frames (trace)
    # -----------------------------------
    def decode_trace(self, frames: List[dict]) -> List[Dict[str, Any]]:
        """
        frames format:
        [
            {"can_id": 256, "data": b"\x01\x02..."},
            ...
        ]
        """

        results = []

        for frame in frames:
            decoded = self.decode_frame(
                frame["can_id"],
                frame["data"]
            )

            results.append({
                "can_id": frame["can_id"],
                "decoded": decoded
            })

        return results

    # -----------------------------------
    # Inspect message definition
    # -----------------------------------
    def get_message_info(self, can_id: int):
        """
        Returns metadata about a CAN message
        """

        message = self.db.get_message_by_frame_id(can_id)

        return {
            "name": message.name,
            "length": message.length,
            "signals": [
                {
                    "name": s.name,
                    "start": s.start,
                    "length": s.length,
                    "factor": s.scale,
                    "offset": s.offset,
                    "unit": s.unit
                }
                for s in message.signals
            ]
        }