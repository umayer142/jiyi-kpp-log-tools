# JIYI K++ log format

## Summary

A K++ log downloaded from `Assistant_k++` is an **ArduPilot DataFlash
(`.bin`) file in which every byte has been XOR'd with `0x37`**. Un-XOR it and
you have a normal self-describing DataFlash stream.

| | Stock ArduPilot | JIYI K++ |
|---|---|---|
| Byte transform | none | every byte `^ 0x37` |
| Message header (after un-XOR) | `0xA3 0x95` | `0x00 0xFF` |
| 3rd byte | message type id | message type id |

The parser auto-detects which of the two it is by counting candidate headers
in the first 64 KB.

Firmware fingerprints found in the `MSG` stream — `JIYI K++ (…)` and a
`P2Prov1 <serial>` line — plus ArduPilot-style parameter names, indicate the
firmware is built on ArduPilot.

## Message framing

Each message is:

```
[header hi] [header lo] [type:u8] [payload ...]
```

`header` is `0x00 0xFF` for K++. `type` indexes into the format table. The
payload length and layout come from the **FMT** message.

## FMT: the self-describing bootstrap

Type `128` is always `FMT`, with a fixed layout so the rest can be read:

```
FMT  length=89  format="BBnNZ"  columns = Type, Length, Name, Format, Columns
```

Each `FMT` row defines one message type: its numeric `Type`, total `Length`
(including the 3-byte header), short `Name`, a `Format` string (one character
per field), and the comma-separated column names.

## Field type characters

| Char | Bytes | Meaning | Notes |
|---|---|---|---|
| `b` / `B` | 1 | int8 / uint8 | |
| `h` / `H` | 2 | int16 / uint16 | |
| `i` / `I` | 4 | int32 / uint32 | |
| `f` | 4 | float32 | |
| `d` | 8 | float64 | |
| `q` / `Q` | 8 | int64 / uint64 | |
| `n` | 4 | string | null-padded |
| `N` | 16 | string | null-padded |
| `Z` | 64 | string | null-padded |
| `c` / `C` | 2 | int16 / uint16 ×0.01 | fixed-point |
| `e` / `E` | 4 | int32 / uint32 ×0.01 | fixed-point |
| `L` | 4 | int32 ×1e-7 | latitude/longitude |
| `M` | 1 | uint8 | flight-mode field |
| `a` | 64 | int16[32] | array |

(These are the standard ArduPilot DataFlash type codes.)

## Event / message streams worth knowing

**`EV` (event id):**

| Id | Meaning |
|---|---|
| 10 | arm |
| 11 | disarm |
| 15 | auto-armed |
| 17 / 18 | landing / landed |
| 28 | lift-off (left the ground) |

JIYI-specific `EV` ids, meanings **inferred**: `52` just before take-off,
`53` just after take-off, `100` manual disarm (?), `101` auto-disarm after
landing (?). An `ERR 20/1` appears at each landing.

**`MSG` (text):** human-readable FC messages, e.g.

- `FcState:Check mag field` — compass/mag problem
- `Arm: Leaning` — refused to arm because the drone is not level
- `Satu N …` — motor `N` hit output saturation

## Decoding

See [`python/jiyi_log.py`](../python/jiyi_log.py) (CLI) or
[`js/parser.js`](../js/parser.js) (browser/Node). Both implement exactly the
framing described above.
