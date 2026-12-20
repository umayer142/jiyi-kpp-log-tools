# jiyi-kpp-log-tools

Open documentation and tools for reading flight logs from the **JIYI K++**
agricultural flight controller and its `Assistant_k++` Windows software.

A K++ log is an **ArduPilot DataFlash (`.bin`) file with every byte XOR'd
with `0x37`**. Once you know that, you can read your own flight logs with
standard tools. This repo documents the format, maps the configuration
screens to their underlying parameters, and ships a small dependency-free
parser so you can decode a log to CSV and inspect what happened in a flight.

> **Not affiliated with JIYI.** "JIYI" and "K++" are trademarks of their
> respective owners. This project is for **reading your own logs and
> interoperability** — it does not modify the flight controller, touch
> firmware, or alter any safety / geofence / licensing feature. See
> [`DISCLAIMER.md`](DISCLAIMER.md).

## Why

The K++ is a closed-source FC used on agricultural spray drones. Its logs
look like noise in any normal log viewer because of the XOR layer, so an
operator who wants to understand a hard landing or a failed take-off has
nothing to open the file with. This repo fills that gap.

## Quick start

No dependencies — just Python 3.

```bash
# summary of a log
python python/jiyi_log.py path/to/LOG.bin

# list every message type and its columns
python python/jiyi_log.py path/to/LOG.bin --list

# dump one message type to CSV (e.g. attitude)
python python/jiyi_log.py path/to/LOG.bin --csv ATT -o att.csv

# print the EV / ERR / MSG / MODE event timeline
python python/jiyi_log.py path/to/LOG.bin --events
```

Example `--events` output from a real flight:

```
MSG  FcState:Check mag field
MODE 5
EV   10          # arm
EV   15          # auto-armed
EV   52          # (JIYI-specific, pre take-off)
...
```

A browser/Node version of the same parser is in [`js/parser.js`](js/parser.js).

## What's in here

| Path | What |
|------|------|
| [`docs/log-format.md`](docs/log-format.md) | The on-disk format: XOR layer, headers, FMT, field types, event codes |
| [`docs/parameters.md`](docs/parameters.md) | Map of `Assistant_k++` screen fields → underlying parameter names |
| [`docs/hardware-m3-tvs-diode.md`](docs/hardware-m3-tvs-diode.md) | A real hardware fault write-up: a dead motor output traced to a leaking TVS diode |
| [`python/jiyi_log.py`](python/jiyi_log.py) | Dependency-free CLI parser (summary / list / CSV / events) |
| [`js/parser.js`](js/parser.js) | Same parser for the browser or Node |

## How to get a log off the FC

In `Assistant_k++`: **Tool → Log download → Refresh → Download**. Files are
saved to `C:\newLogFile`. If the download sticks at 0%, make sure only one
copy of the software is running, that it is not launched from inside a RAR
archive, and that the `C:\newLogFile` folder already exists.

## Status / scope

This is a reverse-engineering **study** of the log format and configuration
UI, written from a few real logs and live sessions. Some message IDs and a
few parameter meanings are marked as inferred — corrections and PRs welcome.

**Deliberately out of scope** (and not provided here): the live serial
protocol client, firmware or parameter-file decryption, and anything that
would read or change the FC's vendor licensing or geofence / no-fly
settings. Those are left out on purpose, for safety and legal reasons.

## Contributing

Open an issue with a sample message type that doesn't decode, or a parameter
whose mapping you can confirm. Please **never attach a real log** to a public
issue — logs contain GPS coordinates of where you flew.

## License

[MIT](LICENSE) © Abdullah Umayer
