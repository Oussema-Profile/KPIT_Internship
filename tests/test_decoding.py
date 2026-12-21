"""Checks the custom decoder against cantools, used as an independent reference."""
import random
import sys
from pathlib import Path

import cantools
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from Decoding.bit_operations import BitOperations
from Decoding.decoder_engine import DecoderEngine
from Importation.data_importer import DataImporter
from Importation.database_builder import DatabaseBuilder
from Importation.validation import ImporterValidator
from Traces.traces_import import TraceImporter

SAMPLES = ROOT / "samples"


@pytest.mark.parametrize("byte_order, endianness", [
    ("little_endian", "intel"),
    ("big_endian", "motorola"),
])
def test_bit_extraction_matches_cantools(byte_order, endianness):
    rng = random.Random(1)
    checked = 0
    while checked < 5000:
        length = rng.randint(1, 32)
        signed = length > 1 and rng.random() < 0.5
        signal = cantools.database.can.Signal(
            "s", rng.randrange(64), length, byte_order=byte_order, is_signed=signed)
        try:
            message = cantools.database.can.Message(1, "m", 8, [signal], strict=True)
        except cantools.database.Error:
            continue  # signal does not fit in 8 bytes
        data = bytes(rng.randrange(256) for _ in range(8))
        expected = message.decode(data, decode_choices=False, scaling=False)["s"]
        actual = BitOperations.extract(
            data, signal.start, length, endianness, "signed" if signed else "unsigned")
        assert actual == expected
        checked += 1


def test_sample_trace_matches_cantools():
    dbc = SAMPLES / "dummy.dbc"
    imported = DataImporter().import_database(can_file=str(dbc), protocol="CAN")["CAN"]
    database = DatabaseBuilder().build_database(ImporterValidator().validate(imported))
    trace = TraceImporter().import_trace(SAMPLES / "dummy_trace.blf")
    decoded = DecoderEngine().decode(trace, database)

    reference = cantools.database.load_file(dbc)
    for message in reference.messages:
        frames = trace.get_frames_by_id(message.frame_id)
        assert frames
        for signal in message.signals:
            samples = decoded.signal_series[f"{message.frame_id}.{signal.name}"].samples
            expected = [message.decode(f.data, decode_choices=False)[signal.name] for f in frames]
            assert [s.physical_value for s in samples] == pytest.approx(expected)
