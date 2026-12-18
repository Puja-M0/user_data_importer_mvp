# Robust User Data Importer MVP

A lightweight, standard-library Python utility for validating and importing comma-separated user records (`ID, Name, Email`) with fault-tolerant error reporting, an interactive CLI, and a local web preview.

## Project Structure

- `main.py` — Interactive terminal menu (`Import User Data`, `View Imported Users`, `Exit`).
- `core/cart.py` — Core file I/O (`read_users`), record validation (`validate_user`), batch import (`import_users`), and tabular display (`display_users`).
- `web_preview.py` — Standard-library HTTP preview server (`127.0.0.1:8000`) for browser/external device preview.
- `data/users.txt` — Sample input records.
- `output/imported_users.txt` — Validated output records.

## Running Locally

### CLI Mode
```bash
cd user_data_importer_mvp
python main.py
```

### Web Preview Mode
```bash
cd user_data_importer_mvp
python web_preview.py --host 127.0.0.1 --port 8000
```
