# Samples

No real flight logs are included here on purpose — a K++ log contains the GPS
coordinates of where you flew and your FC serial number.

To make your own sample output from a log you own:

```bash
python ../python/jiyi_log.py YOUR_LOG.bin --list          > types.txt
python ../python/jiyi_log.py YOUR_LOG.bin --events        > events.txt
python ../python/jiyi_log.py YOUR_LOG.bin --csv ATT -o att.csv
```

If you want to contribute a sample, share **decoded, non-sensitive** output
(for example a `--list` dump, or a message type that has no position data) —
never the raw `.bin`.
