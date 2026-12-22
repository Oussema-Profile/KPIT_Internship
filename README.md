# Automotive Signal Analyzer and Trace Decoding Software

A Windows desktop application that turns raw CAN bus recordings into readable, plotted engineering signals.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52)
![CAN](https://img.shields.io/badge/Bus-CAN-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6)

Built during a summer internship at **KPIT Technologies** (Sfax, June 2026) as part of an engineering degree at ENET'Com Sfax. The full internship report is in [`README.pdf`](README.pdf).

## Overview

A CAN trace is only a list of timestamps, identifiers and hexadecimal bytes. This application combines the trace with a signal database (DBC, Excel or CSV), decodes every signal into physical values and plots them on synchronized time axes, with two measurement cursors and a signal inspector.

![Signal plots and inspector](docs/screenshots/workspace.png)

| Welcome page | Door signals decoded as Open and Closed |
|---|---|
| ![Welcome page](docs/screenshots/welcome.png) | ![Signal inspector](docs/screenshots/signal-inspector-door.png) |

## Features

- Import CAN databases from DBC, Excel (`.xlsx`, `.xls`) or CSV files, with required-column validation
- Import traces from binary BLF files or text `.ttl` logs
- Decode Intel and Motorola, signed and unsigned signals, with factor and offset
- Show single-bit signals such as doors, switches and status flags as Open/Closed, On/Off or Active/Inactive
- Browse and filter frames and signals in the Signal Explorer
- Plot several signals with linked time axes, zoom, pan and two time cursors that report the time difference
- Click a data point to see its timestamp, raw value and physical value
- Export the plot data as CSV or the plot as an image (PNG, SVG and other formats)
- Toggle grid lines, and reopen recent projects from a local file cache

## Technical highlights

| Area | What was done | Where |
|---|---|---|
| Bit extraction | Own implementation of Intel and DBC Motorola bit numbering and two's complement | [`bit_operations.py`](src/Decoding/bit_operations.py) |
| Verification | Compared with `cantools` on random signal layouts and on the sample trace | [`test_decoding.py`](tests/test_decoding.py) |
| Common data model | DBC, Excel and CSV inputs become the same frame and signal classes | [`database_builder.py`](src/Importation/database_builder.py) |
| Validation | Missing columns in an Excel database are rejected with a clear message | [`validation.py`](src/Importation/validation.py) |
| Trace parsing | One frame model for both trace formats, indexed by CAN ID | [`Traces/`](src/Traces) |
| Persistence | Imported files are copied to a per-user cache | [`Projects/`](src/Projects) |
| Packaging | PyInstaller one-directory build for Windows | [`build.ps1`](build.ps1) |

## Architecture

![Global architecture](docs/diagrams/global-architecture.jpg)

The application has five modules: database import, trace parsing, decoding, projects and visualization. Both parsing paths produce the same internal frame model, so the decoder does not depend on the original file format.

<details>
<summary>Decoding sequence</summary>

![Decoding sequence](docs/diagrams/decoding-sequence.png)

</details>

<details>
<summary>Excel database import</summary>

![Excel import sequence](docs/diagrams/excel-import-sequence.jpg)

When an Excel file is imported, the user chooses CAN or LIN, and a file with missing columns is refused.

| Protocol choice | Validation error |
|---|---|
| ![Select protocol](docs/screenshots/select-protocol.png) | ![Invalid structure](docs/screenshots/invalid-excel-structure.png) |

</details>

<details>
<summary>Trace parsing</summary>

![Trace parsing](docs/diagrams/trace-parsing.jpg)

</details>

<details>
<summary>Exporting plot data</summary>

![Export dialog](docs/screenshots/export-plot.png)

The Export button opens the pyqtgraph export dialog. Choose "CSV of original plot data" or an image format.

</details>

## Getting started

Download the project folder (**Code > Download ZIP** on GitHub, then extract it) or clone it, and run it on your Windows desktop. Python 3.10 or later is required. No other setup is needed.

```bash
git clone https://github.com/Oussema-Profile/KPIT_Internship.git
cd KPIT_Internship
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

### Try it with the sample files

The [`samples/`](samples) folder holds example data. In the application, load a database first, then a trace.

| Database | Trace | What you get |
|---|---|---|
| `dummy.dbc` | `dummy_trace.blf` | 6 signals: vehicle speed, counters and door states |
| `vehicle_mixed.dbc` | `vehicle_mixed_trace.blf` or `.ttl` | 7 frames, 16 signals, same data in both trace formats |
| `CAN_Database.xlsx` | `Excel_BLF.blf` | 200 frames and 3522 signals from an Excel database |

### Run the tests

```bash
pip install pytest
python -m pytest tests
```

### Build a standalone executable

```powershell
pip install pyinstaller
.\build.ps1
```

This creates `dist\AutoTrace Analyzer\AutoTrace Analyzer.exe` (release) and a debug version with a console. Share the whole `dist\AutoTrace Analyzer` folder, not only the `.exe`.

## Input formats

**Excel or CSV (CAN)** needs these columns: `Frame_Name`, `CAN_ID` (or `Frame_ID`), `Signal_Name`, `Start_Bit`, `Signal_Length`, `Endianness`, `Scaling_Factor`, `Offset`, `Unit` (or `Physical Units`), `Description`. `Signedness` is optional and defaults to unsigned. Frame columns can be filled once for several signal rows.

**Text `.ttl` trace** has one frame per line, separated by spaces: timestamp, channel, ID, DLC, data bytes. Lines starting with `#` are ignored. Write the ID and the bytes with a `0x` prefix, because unprefixed numbers made only of digits are read as decimal.

```text
# Timestamp Channel Frame_ID DLC Payload_Bytes...
0.010000 1 0x100 8 0x40 0x1F 0x82 0x00 0x00 0x00 0x00 0x00
```

This is a text layout specific to this project, not a vendor's binary logger format.

## Repository layout

```text
GUI/             PyQt6 interface: pages, panels, dark and light styles, assets
src/
  Importation/   database import, validation, data models
  Traces/        BLF and TTL parsers
  Decoding/      bit extraction, scaling, value formatting, decoder engine
  Projects/      recent projects and file cache
  main.py        entry point
samples/         example databases and traces
tests/           decoder tests
docs/            screenshots and diagrams
build.ps1        Windows executable build (build.bat does the same)
README.pdf       internship report
```

## Limitations and next steps

- Only CAN is decoded. LIN spreadsheets can be imported, but LIN frames are not decoded, and `.ldf` files are not parsed.
- Multiplexed signals are not handled.
- Performance on very large traces has not been measured.

Possible extensions: LIN decoding, ARXML import, live CAN interface and UDS diagnostics.

## Author

**Oussema Elloumi**, engineering student at ENET'Com Sfax. Supervisor at KPIT: Mr. Mohamed Trabelsi.
