# Disclaimer

- This project is **not affiliated with, endorsed by, or connected to JIYI**
  (极翼) or any of its distributors. "JIYI", "K++" and `Assistant_k++` are
  trademarks of their respective owners and are used here only to describe
  what the format belongs to.

- The purpose of this project is **interoperability and reading your own
  flight logs** — understanding your own flights, diagnosing incidents, and
  education. Reverse-engineering a file format for interoperability with data
  you own is the only thing done here.

- This project **does not** modify the flight controller, flash or decrypt
  firmware, implement the live serial protocol, or read/write any vendor
  licensing, paid-feature, or geofence / no-fly parameter. Those are
  intentionally excluded.

- **Do not** use anything here to disable, bypass, or weaken a drone's
  safety behaviour, geofencing, or no-fly enforcement. Doing so can be
  dangerous and is illegal in most countries. Always follow your local
  civil-aviation rules.

- Provided "as is", without warranty of any kind. You are responsible for
  how you use it. Decoded values (especially inferred message IDs and
  parameter meanings) may be wrong — verify before relying on them.

- **Never publish a real log file.** Logs contain GPS coordinates of where
  you flew and your FC serial number.
