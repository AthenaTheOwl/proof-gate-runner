# File reader

Put the input filename in a JSON file, for example `{"input": "notes.txt"}`.
Run `python src/main.py config.json audit.log` to print the contents. The log
records each read attempt. A timeout gets one retry.
