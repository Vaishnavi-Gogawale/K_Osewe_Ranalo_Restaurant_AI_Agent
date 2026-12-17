
from pathlib import Path
from threading import RLock
from typing import Any

from openpyxl import load_workbook

# Workbook is stored in the project root.
DB_FILE = Path(__file__).resolve().parent.parent / "restaurant_database.xlsx"

LOCK = RLock()

# Existing backend sheet names -> Excel workbook sheet names
SHEET_MAP = {
    "table": "Tables",
    "tables": "Tables",
    "advance_booking": "Bookings",
    "menu": "Menu",
    "bookings": "Bookings",
    "customers": "Customers",
    "orders": "Orders",
    "order_items": "Order_Items",
    "cancellations": "Cancellations",
}


def _sheet_name(name: str) -> str:
    return SHEET_MAP.get(name.lower(), name)


def _open_workbook():
    if not DB_FILE.exists():
        raise FileNotFoundError(f"Database not found: {DB_FILE}")

    return load_workbook(DB_FILE)


def get_sheet_data(sheet_name: str) -> list[dict[str, Any]]:
    actual_name = _sheet_name(sheet_name)

    with LOCK:
        wb = _open_workbook()
        try:
            if actual_name not in wb.sheetnames:
                raise ValueError(f"Sheet '{actual_name}' does not exist")

            ws = wb[actual_name]
            headers = [cell.value for cell in ws[1]]
            rows = []

            for values in ws.iter_rows(min_row=2, values_only=True):
                if not any(value is not None for value in values):
                    continue

                row = {
                    str(headers[i]): values[i]
                    for i in range(min(len(headers), len(values)))
                    if headers[i] is not None
                }

                # Keep compatibility with the existing booking code.
                if actual_name == "Tables":
                    row["Table"] = row.get("Table_ID", "")
                rows.append(row)

            return rows
        finally:
            wb.close()


def append_to_sheet(sheet_name: str, data: dict[str, Any]):
    actual_name = _sheet_name(sheet_name)

    with LOCK:
        wb = _open_workbook()
        try:
            if actual_name not in wb.sheetnames:
                raise ValueError(f"Sheet '{actual_name}' does not exist")

            ws = wb[actual_name]
            headers = [cell.value for cell in ws[1]]

            # Add new columns when existing backend sends extra fields.
            for key in data:
                if key not in headers:
                    headers.append(key)
                    ws.cell(row=1, column=len(headers), value=key)

            row_values = [data.get(header, "") for header in headers]
            ws.append(row_values)
            wb.save(DB_FILE)

            return {"status": "success", "message": "Record saved"}

        finally:
            wb.close()


def update_sheet_row(
    sheet_name: str,
    key_column: str,
    key_value: Any,
    update_values: dict[str, Any],
):
    actual_name = _sheet_name(sheet_name)

    # Compatibility with old Table column name.
    if actual_name == "Tables" and key_column == "Table":
        key_column = "Table_ID"

    with LOCK:
        wb = _open_workbook()
        try:
            if actual_name not in wb.sheetnames:
                raise ValueError(f"Sheet '{actual_name}' does not exist")

            ws = wb[actual_name]
            headers = [cell.value for cell in ws[1]]

            if key_column not in headers:
                raise ValueError(f"Column '{key_column}' not found in '{actual_name}'")

            key_index = headers.index(key_column) + 1

            for key, value in update_values.items():
                if key not in headers:
                    headers.append(key)
                    ws.cell(row=1, column=len(headers), value=key)

            for row_number in range(2, ws.max_row + 1):
                if str(ws.cell(row=row_number, column=key_index).value) == str(key_value):
                    for key, value in update_values.items():
                        column = headers.index(key) + 1
                        ws.cell(row=row_number, column=column, value=value)

                    wb.save(DB_FILE)
                    return {"status": "success", "message": "Record updated"}

            return {"status": "error", "message": "Record not found"}

        finally:
            wb.close()
