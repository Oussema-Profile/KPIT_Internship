# Automotive Signal Analyzer and Trace Decoding Software

A desktop application that turns raw CAN bus recordings into readable, plotted engineering signals.

![Python](https://img.shields.io/badge/Python-3-3776AB)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52)
![CAN](https://img.shields.io/badge/Bus-CAN-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6)

Built during a summer internship at **KPIT Technologies** (Sfax, June 2026).

## Overview

A CAN trace is only a list of timestamps, identifiers and hexadecimal bytes. This application combines the trace with a signal database (DBC or Excel), decodes each signal into physical values and plots them on synchronized time axes.

## Demo

_Video coming soon._

![Synchronized signal plots](docs/screenshots/signal-plots.png)

| Welcome page | Signal inspector |
|---|---|
| ![Welcome page](docs/screenshots/welcome.png) | ![Signal inspector](docs/screenshots/signal-inspector.png) |

## Features

- Import CAN databases from DBC, Excel (`.xlsx`, `.xls`) or CSV files, with required-column validation
- Import traces from binary BLF files or text `.ttl` logs
- Decode Intel and Motorola, signed and unsigned signals, with factor and offset
- Browse and filter frames and signals in the Signal Explorer
- Plot several signals with linked X axes, zoom, pan and two time cursors
- Inspect signal metadata, statistics and individual samples
- Reopen recent projects from a local file cache

## Technical highlights

| Area | What was done | Where |
|---|---|---|
| Bit extraction | Own implementation of Intel and DBC Motorola bit numbering, two's complement | [`bit_operations.py`](src/Decoding/bit_operations.py) |
| Verification | Compared with `cantools` on random signal layouts and on the sample trace | [`test_decoding.py`](tests/test_decoding.py) |
| Common data model | DBC and spreadsheet inputs are converted to the same frame and signal classes | [`database_builder.py`](src/Importation/database_builder.py) |
| Trace parsing | One frame model for both trace formats, indexed by CAN ID | [`Traces/`](src/Traces) |
| Persistence | Imported files are copied to a per-user cache | [`Projects/`](src/Projects) |
| Packaging | PyInstaller one-directory build for Windows | [`build.ps1`](build.ps1) |

## Architecture

```mermaid
flowchart LR
    DB[DBC / Excel / CSV] --> IMP[Import and validation]
    IMP --> MODEL[Communication database]
    TR[BLF / TTL trace] --> PARSE[Trace parser]
    PARSE --> FRAMES[Trace database]
    MODEL --> DEC[Decoder engine]
    FRAMES --> DEC
    DEC --> UI[PyQt6 and pyqtgraph interface]
    PM[Project manager and cache] -.-> IMP
    PM -.-> PARSE
```

## Getting started

Requirements: Python 3.10 or later. The application is developed for Windows.

```bash
git clone https://github.com/Oussema-Profile/KPIT_Internship.git
cd KPIT_Internship
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

Then load [`samples/dummy.dbc`](samples/dummy.dbc), followed by [`samples/dummy_trace.blf`](samples/dummy_trace.blf).

### Run the tests

```bash
pip install pytest
python -m pytest tests
```

### Build the executable

```powershell
pip install pyinstaller
.\build.ps1
```

## Input formats

**Excel or CSV (CAN)** needs these columns: `Frame_Name`, `CAN_ID`, `Signal_Name`, `Start_Bit`, `Signal_Length`, `Endianness`, `Scaling_Factor`, `Offset`, `Unit`, `Description`. `Signedness` is optional and defaults to unsigned.

**Text `.ttl` trace** has one frame per line, separated by spaces: timestamp, channel, ID, DLC, data bytes. Write IDs and bytes with a `0x` prefix, because unprefixed numbers made only of digits are read as decimal.

```text
0.010 1 0x100 8 0x10 0x27 0x01 0x00 0x00 0x00 0x00 0x00
```

This is a text layout specific to this project, not a vendor's binary logger format.

## Repository layout

```text
GUI/             PyQt6 interface: pages, panels, styles, assets
src/
  Importation/   database import, validation, data models
  Traces/        BLF and TTL parsers
  Decoding/      bit extraction, scaling, decoder engine
  Projects/      recent projects and file cache
  main.py        entry point
samples/         example database and trace
tests/           decoder tests
docs/            screenshots and demo script
README.pdf       detailed documentation
```

## Limitations and next steps

- Only CAN is decoded. LIN spreadsheets can be imported, but LIN frames are not decoded.
- LDF files are not supported.
- Multiplexed signals are not handled.
- Performance on large traces has not been measured.

Possible extensions: LIN decoding, ARXML import, live CAN interface and UDS diagnostics.

## Author

**Oussema Elloumi**, engineering student at ENET'Com Sfax ([GitHub](https://github.com/Oussema-Profile))
