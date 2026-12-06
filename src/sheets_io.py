"""Google Sheets round trip for labeling. Runs in Colab only.

export_sheet() writes a DataFrame to a new Sheet in a Drive folder.
read_sheet() reads it back as strings.
add_dropdowns() adds data validation to named columns.
"""
import pandas as pd

_gc = None


def client():
    """Authorize gspread with the Colab user's Google account (cached)."""
    global _gc
    if _gc is None:
        from google.colab import auth
        auth.authenticate_user()
        import gspread
        from google.auth import default
        creds, _ = default()
        _gc = gspread.authorize(creds)
    return _gc


def find_sheet(title, folder_id):
    """Return the open Spreadsheet with this title in the folder, or None."""
    gc = client()
    files = gc.list_spreadsheet_files(title=title, folder_id=folder_id)
    return gc.open_by_key(files[0]["id"]) if files else None


def export_sheet(df, title, folder_id, dropdowns=None, overwrite=False):
    """Create a Sheet from df. Refuses to replace an existing Sheet unless overwrite=True,
    so a half-labeled sheet is never wiped by re-running a cell."""
    gc = client()
    existing = find_sheet(title, folder_id)
    if existing is not None:
        if not overwrite:
            raise RuntimeError(f"Sheet {title!r} already exists: {existing.url}. "
                               "Read it back instead, or pass overwrite=True.")
        gc.del_spreadsheet(existing.id)
    sh = gc.create(title, folder_id=folder_id)
    ws = sh.sheet1
    values = [df.columns.tolist()] + df.fillna("").astype(str).values.tolist()
    ws.update(values=values, range_name="A1")
    ws.freeze(rows=1)
    if dropdowns:
        add_dropdowns(sh, ws, df.columns.tolist(), dropdowns, n_rows=max(len(df), 1))
    print(f"Created {title}: {sh.url}")
    return sh.url


def add_dropdowns(sh, ws, header, dropdowns, n_rows=1000):
    """Add ONE_OF_LIST validation under each header column named in dropdowns."""
    requests = []
    for col, vals in dropdowns.items():
        if col not in header:
            continue
        ci = header.index(col)
        requests.append({"setDataValidation": {
            "range": {"sheetId": ws.id, "startRowIndex": 1, "endRowIndex": n_rows + 1,
                      "startColumnIndex": ci, "endColumnIndex": ci + 1},
            "rule": {"condition": {"type": "ONE_OF_LIST",
                                   "values": [{"userEnteredValue": v} for v in vals]},
                     "strict": True, "showCustomUi": True},
        }})
    if requests:
        sh.batch_update({"requests": requests})


def read_sheet(title, folder_id):
    """Read a Sheet back as a DataFrame of strings (no type guessing)."""
    sh = find_sheet(title, folder_id)
    if sh is None:
        raise FileNotFoundError(f"No sheet named {title!r} in folder {folder_id}")
    rows = sh.sheet1.get_all_values()
    return pd.DataFrame(rows[1:], columns=rows[0])
