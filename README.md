# KPIT Automotive Signal Analyzer

A Windows desktop application for automotive CAN signal database management, trace file decoding, and time-series signal visualization.

The **KPIT Automotive Signal Analyzer** provides a platform to map vehicle communication databases against raw captured network traces. The software decodes hexadecimal CAN bus traffic into physical engineering values and renders synchronized plots for signal inspection and timing measurements.

---

## Overview

### What the Software Does

The KPIT Automotive Signal Analyzer bridges the gap between raw CAN network logs recorded from a vehicle bus and high-level engineering analytics. 

Automotive Controller Area Networks (CAN) transmit data in compact binary messages consisting of arbitration IDs and payload byte arrays. Without a corresponding database definition, raw payloads cannot be interpreted. This application reads network databases, extracts message definitions, parses captured trace logs, matches frame IDs, extracts bit fields, applies scaling and offset parameters, and renders time-series graphs for visual analysis.

### Who It Is For

* Automotive validation and test engineers analyzing vehicle test track or test bench log files.
* ECU and embedded software developers verifying CAN message transmission, payload encoding, and signal timing.
* Systems integration engineers diagnosing inter-ECU communication behavior and signal transitions.

### The Problem It Solves

Raw CAN logs recorded by bus loggers contain lines of un-decoded hexadecimal payloads. Manually locating bit ranges and computing scaling equations for thousands of messages is slow and error-prone. This software automates:

* Loading standard `.dbc` databases and `.xlsx` / `.xls` signal matrices.
* Parsing binary `.blf` logs and text `.ttl` trace logs.
* Automatic bit extraction across Intel (Little Endian) and Motorola (Big Endian) bit orderings.
* Physical value conversion using linear scaling formulas ($y = ax + b$).
* Multi-signal graph plotting with dual-cursor timing measurements.

---

## Key Features

### Database Management

* **DBC Database Import**: Import Vector `.dbc` CAN database files.
* **Excel Database Import**: Import CAN signal definitions from `.xlsx` and `.xls` Excel spreadsheets.
* **Metadata Extraction**: Extracts Frame Name, CAN Arbitration ID, Signal Name, Start Bit, Bit Length, Endianness, Signedness, Scaling Factor, Offset, Unit, and Description.
* **Spreadsheet Forward-Fill**: Resolves grouped frame rows where frame-level metadata is specified once for multiple signal definitions.

### Trace Analysis and Parsing

* **BLF Trace Parsing**: Reads binary `.blf` log files captured from Vector hardware loggers.
* **TTL Trace Parsing**: Reads text-based `.ttl` CAN trace logs.
* **Frame Indexing**: Groups extracted trace frames by CAN ID for rapid lookups during decoding.
* **Payload Extraction**: Captures timestamps, arbitration IDs, Data Length Code (DLC), and payload byte strings per message.

### CAN Signal Decoding

* **Bit Extraction Engine**: Bit extraction handling both Intel (Little Endian) and Motorola (Big Endian) bit orderings.
* **Numeric Encoding**: Supports both unsigned (`uint`) and signed (`int` two's complement) integer signals.
* **Engineering Value Formula**: Calculates physical values using linear formula:

$$\text{Physical Value} = \text{Raw Value} \times \text{Scaling Factor} + \text{Offset}$$

* **Boolean and State Decoding**: Maps single-bit or numeric flag values (0 = False, 1 = True).
* **Bounds Checking**: Guards against bit positions exceeding the received payload byte length.

### Interactive Visualization Workspace

* **Synchronized Multi-Signal Plots**: Displays stacked time-series plots.
* **Linked X-Axes**: Synchronizes zoom and pan across active signal plots simultaneously.
* **Dual Measurement Cursors**: Position two interactive vertical cursors on the plots to measure the time difference between two points.
* **Data Point Click Inspector**: Click any point on a graph to view its exact timestamp, raw value, physical value, signal metadata, and unit in the inspector panel.
* **Dynamic Plot Management**: Toggle signal visibility, add/remove signal plots dynamically, or clear the workspace.
* **Performance Optimization**: Hides scatter point markers for datasets larger than 500 points to preserve fluid rendering.

### GUI Overview

* **PyQt6 Desktop Interface**: Modern visual interface with customized styling.
* **Welcome Page**: Home page providing quick-start actions and persistent recent project history.
* **Ribbon and Status Bar**: Top action ribbon for file imports and bottom status bar displaying active cursor metrics and system notifications.

---

## Supported File Formats

The application accepts two categories of files: **Database Definitions** and **Trace Logs**.

```text
Input Files
├── Databases (How to interpret CAN frames)
│   ├── .dbc (Vector CAN Database format)
│   └── .xlsx / .xls (Controlled Excel CAN Database spreadsheet)
└── Traces (Raw recorded bus traffic)
    ├── .blf (Binary Logging Format)
    └── .ttl (Text Trace Log format)
```

### DBC Database

* **Extension**: `.dbc`
* **Purpose**: Industry-standard text format defining CAN frames, signals, multiplexing, and network nodes.

### XLSX / XLS CAN Database

* **Extensions**: `.xlsx`, `.xls`
* **Purpose**: Spreadsheet-based database layout for custom CAN signal definitions.
* **Required Columns**: The imported Excel file must contain a single sheet with the following required columns:

| Column Name | Required | Description | Example Values |
| :--- | :---: | :--- | :--- |
| `Frame_Name` | Yes | Name of the CAN message frame | `Engine_Status`, `ABS_Data` |
| `CAN_ID` | Yes | Arbitration ID (Decimal or Hexadecimal `0x...`) | `256`, `0x100` |
| `Signal_Name` | Yes | Unique name of the signal within the frame | `Engine_Speed`, `Vehicle_Speed` |
| `Start_Bit` | Yes | Zero-based starting bit index of the signal | `0`, `16`, `32` |
| `Signal_Length` | Yes | Number of bits occupied by the signal | `8`, `16`, `32` |
| `Endianness` | Yes | Byte order: `Intel` or `Motorola` | `Intel`, `Motorola` |
| `Scaling_Factor` | Yes | Multiplicative factor for raw-to-physical conversion | `0.125`, `1.0` |
| `Offset` | Yes | Additive offset for raw-to-physical conversion | `0.0`, `-40.0` |
| `Unit` | Yes | Physical unit of measurement | `rpm`, `km/h`, `degC`, `V` |
| `Description` | Yes | Descriptive text or signal comments | `Engine crankshaft speed` |

### BLF Trace

* **Extension**: `.blf`
* **Purpose**: Compact binary log file format recorded by Vector CANalyzer / CANoe loggers.

### TTL Trace

* **Extension**: `.ttl`
* **Purpose**: Plain text space-delimited CAN log file.
* **Expected Line Structure**:

```text
# Timestamp Channel Frame_ID DLC Payload_Bytes...
0.012345 1 0x100 8 12 34 56 78 9A BC DE F0
0.024567 1 256   8 11 22 33 44 55 66 77 88
```

---

## Database and Trace Relationship

The database and trace file contain complementary types of information:

```text
+-------------------------------------------------------------------+
|                     CAN DATABASE (.dbc / .xlsx / .xls)            |
|  Defines HOW to decode CAN IDs into signals:                      |
|  CAN ID 0x100 -> Frame "Engine_Data"                              |
|    - Signal "Engine_RPM": StartBit=0, Length=16, Scale=0.25       |
+-------------------------------------------------------------------+
                                  │
                                  ▼ (Matches CAN ID)
+-------------------------------------------------------------------+
|                          TRACE FILE (.blf / .ttl)                 |
|  Contains WHAT was recorded on the physical bus over time:        |
|  Time 0.01s | CAN ID 0x100 | Data [0x1F, 0x40, 0x00, ...]       |
|  Time 0.02s | CAN ID 0x100 | Data [0x20, 0x00, 0x00, ...]       |
+-------------------------------------------------------------------+
                                  │
                                  ▼ (Applies Bit Extraction & Scaling)
+-------------------------------------------------------------------+
|                        DECODED TIME-SERIES                        |
|  Time 0.01s -> Engine_RPM = 2000.0                                |
|  Time 0.02s -> Engine_RPM = 2048.0                                |
+-------------------------------------------------------------------+
```

### Key Concept

* If a CAN ID appears in the **Trace File** but is **not defined in the Database**, the application cannot decode its signals and will skip that frame.
* Ensure the loaded database contains definitions for all CAN IDs present in the trace recording.

---

## Installation

The application can be run as a standalone pre-packaged Windows executable or from source code.

### Standalone Windows Application

The packaged application is distributed as a self-contained folder. No Python installation or command-line execution is required for end users.

1. Obtain the distribution folder: `AutoTrace Analyzer/`
2. Launch `AutoTrace Analyzer.exe`.

The application stores user runtime data separately from the application installation directory in `%LOCALAPPDATA%\AutoTrace Analyzer\`.

### Running from Source

#### Prerequisites

* Operating System: Windows 10 / 11 (64-bit)
* Python Version: Python 3.10+ installed and available on system path.

#### Step 1: Navigate to Project Directory

```bash
cd KPIT_Internship
```

#### Step 2: Create and Activate Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

#### Step 3: Install Required Dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Launch Application

```bash
python src/main.py
```

---

## User Guide

### 1. Launch the Application

Launch `AutoTrace Analyzer.exe` (or run `python src/main.py`). The loading screen initializes application components and displays the Welcome Page.

### 2. Import a CAN Database

Click **Load CAN Database** on the Welcome Page (or click **Import DBC** / **Import Excel** on the top Workspace Ribbon):

* Select a `.dbc` Vector database file, or
* Select a `.xlsx` or `.xls` Excel CAN database spreadsheet.

Upon import, the status bar confirms database loading and displays the count of parsed frames and signals.

### 3. Inspect Frames and Signals

Switch to the Analytics Workspace. The **Signal Explorer** on the left panel displays available CAN frames and their child signals. Use the search bar to filter by signal name, frame name, or CAN ID.

### 4. Import a Trace

Click **Import BLF** or **Import TTL** on the Workspace Ribbon and select your recorded `.blf` or `.ttl` trace file.

### 5. Decode Signals

The decoding engine automatically matches arbitration IDs from the trace against the active database definitions, performing bit extraction and scaling for every frame timestamp.

### 6. Analyze Signals in the Workspace

1. In the **Signal Explorer**, double-click a signal or check its box under **Active Signals** to plot it.
2. The central plot area renders a time-series graph for that signal.
3. Position **Cursor 1** and **Cursor 2** to measure timing differences ($\Delta t = t_2 - t_1$).
4. Click any data point on a signal curve to view its properties in the right-hand **Signal Inspector**.

---

## GUI Overview

The main window consists of five primary areas:

```text
+-----------------------------------------------------------------------------------+
|                                 WORKSPACE RIBBON                                  |
| [Welcome] | [Import DBC] [Import Excel] | [Import BLF] [Import TTL]              |
+-----------------------+-----------------------------------+-----------------------+
|   SIGNAL EXPLORER     |       CENTRAL PLOT WORKSPACE      |   SIGNAL INSPECTOR    |
|   (Left Panel)        |       (PyQtGraph Stack)           |   (Right Panel)       |
|                       |                                   |                       |
| Search Filter         |  Signal Plot 1                    | Active Signal Name    |
|                       |  |---[Cursor 1]----[Cursor 2]---| |                       |
| Frame Tree            |                                   | Signal Metadata       |
|   ├── Frame           |  Signal Plot 2                    |   - Frame ID, Bits    |
|   │   └── Signal      |  |------------------------------| |   - Scale, Offset     |
|                       |                                   |                       |
| Active Signals List   |  Point Inspector                  | Decoded Physical Value|
+-----------------------+-----------------------------------+-----------------------+
|                                  BOTTOM STATUS BAR                                |
|  Status: Ready | Message... | Cursor 1: 2.100s | Cursor 2: 6.350s | Delta: 4.250s     |
+-----------------------------------------------------------------------------------+
```

### Workspace Ribbon

Top action bar used to access database and trace import actions and navigate between screens.

### Signal Explorer

Left panel used to search, filter, and browse available CAN frames and signals, as well as manage active signal plots.

### Plot Workspace

Center area displaying decoded signal values as synchronized time-series plots with interactive vertical cursors.

### Signal Inspector

Right panel displaying detailed metadata, bit range, scaling factor, and exact decoded values for the selected signal or data point.

### Status Bar

Bottom bar displaying application status, system messages, cursor positions, and timing measurements.

---

## CAN Signal Decoding

### Bit Extraction

CAN message payloads consist of up to 8 bytes (64 bits, indexed $0 \dots 63$). A signal definition specifies:

* **Start Bit**: The starting bit position in the byte payload.
* **Signal Length**: Total number of bits occupied by the signal.
* **Endianness**: Byte ordering convention used across payload bytes.

### Endianness

#### Intel / Little Endian

The least significant bit (LSB) of the signal is associated with the specified start bit, and subsequent signal bits follow increasing CAN bit positions according to the application's decoding implementation.

#### Motorola / Big Endian

The signal uses Motorola/DBC bit ordering, where the start bit identifies the signal's most significant bit (MSB) and extraction follows standard DBC bit-order rules.

### Signed and Unsigned Signals

Once raw bits are extracted into an integer value:

1. **Unsigned**: Interpreted directly as a non-negative integer.
2. **Signed**: If the signal is specified as signed, two's complement conversion is applied based on the bit length:

$$\text{If } \text{Raw} \ge 2^{(\text{Length}-1)} \implies \text{Raw} = \text{Raw} - 2^{\text{Length}}$$

### Scaling and Offset

After raw bit extraction and signedness conversion, the physical engineering value is calculated using linear transformation:

$$\text{Physical Value} = (\text{Raw Value} \times \text{Scaling Factor}) + \text{Offset}$$

#### Example Calculation *(Illustrative Example Only)*

```text
Payload: 04 00
Signal: Start_Bit = 0
Signal_Length = 16 bits
Endianness: Intel
Scaling_Factor: 0.25
Offset: 0

Raw Value = 0x0004 = 4

Physical Value = 4 × 0.25 + 0 = 1.0
```

---

## Example Workflow

The following workflow illustrates the typical usage sequence *(Example only)*:

1. **Launch Application**: Open `AutoTrace Analyzer.exe`.
2. **Import Database**: Load a CAN database (`.dbc`, `.xlsx`, or `.xls`).
3. **Inspect Database**: The Signal Explorer populates with available frames and signals.
4. **Import Trace**: Load a CAN trace file (`.blf` or `.ttl`).
5. **Automatic Decoding**: The application matches CAN IDs and decodes signals across trace timestamps.
6. **Plot Signals**: Select signals from the Signal Explorer to render their waveforms in the workspace.
7. **Analyze Signals**: Move Cursor 1 and Cursor 2 to evaluate signal values and measure timing intervals ($\Delta t = t_2 - t_1$).

---

## File Compatibility

| File Type | Extension | Purpose |
| :--- | :---: | :--- |
| **CAN Database** | `.dbc` | CAN frame and signal definitions |
| **CAN Database** | `.xlsx` / `.xls` | Controlled CAN signal definition spreadsheet |
| **CAN Trace** | `.blf` | Recorded CAN bus binary trace log |
| **CAN Trace** | `.ttl` | Text-based CAN trace log |

---

## Project Architecture

High-level data flow through the application:

```text
CAN Database (.dbc / .xlsx / .xls)
           │
           ▼
    Database Import
           │
           ▼
    Trace Import (.blf / .ttl)
           │
           ▼
    CAN Frame Matching
           │
           ▼
     Signal Decoding
           │
           ▼
  Decoded Signal Data
           │
           ▼
  Workspace Visualization
```

### Core Architecture Components

* **Importation Engine**: Handles `.dbc` parsing via `cantools` and `.xlsx` / `.xls` parsing via `pandas` (`openpyxl` / `xlrd`).
* **Trace Engine**: Parses `.blf` binary traces via `python-can` and `.ttl` text traces via line parsing.
* **Decoding Engine**: Matches CAN IDs between database and trace, extracts bit fields for Intel/Motorola orderings, and applies linear scaling formulas.
* **Visualization Layer**: Multi-chart time-series plotting powered by `pyqtgraph` with synchronized X-axes and measurement cursors.

---

## Technology Stack

The application is built using the following libraries:

* **Python**: Core programming language (3.10+)
* **PyQt6**: Desktop GUI framework
* **pyqtgraph**: Scientific time-series graphing library
* **pandas**: Spreadsheet data processing
* **openpyxl / xlrd**: Excel `.xlsx` and `.xls` spreadsheet parsers
* **python-can**: Binary `.blf` trace log reader
* **cantools**: DBC database parser
* **NumPy**: Array numerical calculations
* **PyInstaller**: Standalone Windows executable packaging

---

## Packaging

Developers can build the standalone Windows executable using PyInstaller.

### Build Scripts

Run either build script from the project root:

```powershell
.\build.ps1
```

or:

```cmd
build.bat
```

### Manual Build Command

```powershell
python -m PyInstaller --noconfirm --clean --onedir --windowed `
    --name "AutoTrace Analyzer" `
    --add-data "GUI;GUI" `
    --add-data "src;src" `
    --collect-all can `
    --collect-all cantools `
    --collect-all pandas `
    --collect-all pyqtgraph `
    --hidden-import openpyxl `
    --hidden-import xlrd `
    src/main.py
```

The output executable is created in: `dist\AutoTrace Analyzer\AutoTrace Analyzer.exe`.

---

## Project Structure

```text
KPIT_Internship/
├── GUI/                        # PyQt6 User Interface package
│   ├── app.py                  # Main Window (SignalAnalyzerWindow)
│   ├── assets/                 # Read-only image assets and logos
│   └── ui/                     # UI components and layout panels
│       ├── loading_page.py     # Loading screen widget
│       ├── panels/             # Workspace panels (Left, Right, Bottom, Workspace, Ribbon)
│       └── styles/             # Application stylesheets
├── src/                        # Core backend Python package
│   ├── main.py                 # Application entry point
│   ├── resource_utils.py       # Resource and user runtime path resolver
│   ├── Decoding/               # Signal bit extraction and scaling engine
│   ├── Importation/            # Database import and schema validation modules
│   ├── Projects/               # Project caching and state manager
│   └── Traces/                 # BLF and TTL trace parsers
├── AutoTrace Analyzer.spec      # PyInstaller build specification
├── build.bat                   # Windows Batch build script
├── build.ps1                   # Windows PowerShell build script
├── requirements.txt            # Python dependencies list
└── README.md                   # Application documentation
```

---

## Testing and Validation

The following components have been verified in the application:

* **Application Startup**: Executable launches and initializes UI components.
* **DBC Import**: Loads and parses CAN frame and signal definitions from `.dbc` files.
* **Excel Import**: Validates required columns and parses signal definitions from `.xlsx` and `.xls` spreadsheets.
* **BLF Trace Parsing**: Extracts timestamps, CAN IDs, DLC, and payload bytes from `.blf` files.
* **TTL Trace Parsing**: Parses plain-text `.ttl` CAN trace logs.
* **Intel Decoding**: Extracts contiguous Little Endian bit fields across byte boundaries.
* **Motorola Decoding**: Extracts Big Endian bit fields following DBC bit ordering rules.
* **Signed and Unsigned Decoding**: Performs signed two's complement and unsigned conversions.
* **Scaling and Offset Conversion**: Applies linear formula $y = ax + b$ to raw extracted values.
* **Multi-Signal Plotting**: Stacked charts render with synchronized X-axis navigation.
* **Cursor Measurements**: Cursors 1 and 2 measure time intervals ($\Delta t = t_2 - t_1$).
* **Point Inspection**: Clicking a data point displays its attributes in the Signal Inspector.

---

## Known Limitations

* **Protocol Focus**: CAN is the primary fully-supported protocol.
* **Multiplexed Signals**: Multiplexing metadata is parsed, but basic sequential signal decoding is applied.
* **Plot Performance**: Scatter point markers are hidden for datasets exceeding 500 points to maintain fluid chart rendering.

---

## Recommended Best Practices

1. **Verify Database CAN IDs**: Ensure CAN arbitration IDs in the database match the IDs recorded in the trace file.
2. **Verify Signal Start Bit and Length**: Check bit definitions against ECU specifications prior to analysis.
3. **Verify Endianness**: Confirm whether signals use Intel (Little Endian) or Motorola (Big Endian) bit ordering.
4. **Verify Scaling Factor and Offset**: Check conversion constants for accurate physical value rendering.
5. **Use Standard `.xlsx` or `.xls` Structure**: Ensure Excel databases contain all required column headers.

---

## FAQ

### Do I need Python to use the packaged executable?

No. The packaged version in `dist\AutoTrace Analyzer\AutoTrace Analyzer.exe` is self-contained and includes the Python runtime and required libraries.

### What Excel formats are supported?

Both `.xlsx` and `.xls` spreadsheet formats are fully supported for the controlled Excel CAN database importer.

### Can I use a DBC database?

Yes. Vector `.dbc` database files can be imported.

### Can I analyze BLF and TTL traces?

Yes. Binary `.blf` and text `.ttl` trace files are supported.

### Why is a signal not decoded?

Signals are only decoded if the corresponding CAN ID and signal definition exist in the loaded database and match the arbitration ID in the trace log.

### Can I visualize multiple signals simultaneously?

Yes. Each active signal is rendered in a stacked chart sharing a synchronized time axis.
