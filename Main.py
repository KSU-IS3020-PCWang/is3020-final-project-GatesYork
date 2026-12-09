
import csv
import math
from pathlib import Path
from datetime import datetime

DATA_FILE = Path(__file__).resolve().parent / "data" / "parlays.csv"
FIELDS = ["id", "date", "sportsbook", "description", "amount", "status", "returned"]


def load_records():
    """Restore saved records; stop safely if an existing file is invalid."""
    records = []
    try:
        with DATA_FILE.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != FIELDS:
                raise ValueError("Unexpected data columns")
            seen = set()
            for row in reader:
                record = dict(row)
                record["id"] = int(row["id"])
                record["amount"] = float(row["amount"])
                record["returned"] = float(row["returned"])
                if (record["id"] <= 0 or record["id"] in seen
                        or not math.isfinite(record["amount"])
                        or not math.isfinite(record["returned"])
                        or record["amount"] <= 0 or record["returned"] < 0
                        or record["status"] not in ["pending", "won", "lost", "void"]
                        or any(not record[key].strip() for key in
                               ["date", "sportsbook", "description"])):
                    raise ValueError("Invalid record")
                if ((record["status"] in ["pending", "lost"] and record["returned"] != 0)
                        or (record["status"] == "void" and record["returned"] != record["amount"])
                        or (record["status"] == "won" and record["returned"] <= record["amount"])):
                    raise ValueError("Result and return do not agree")
                seen.add(record["id"])
                records.append(record)
    except FileNotFoundError:
        pass
    except (OSError, UnicodeError, csv.Error, ValueError, TypeError, KeyError, AttributeError) as error:
        print(f"Cannot load history: {error}. No records were changed.")
        return None
    return records


def save_records(records):
    """Save all records and report whether writing succeeded."""
    try:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        # Replace the old file only after a complete new file is written.
        temporary = DATA_FILE.with_suffix(".tmp")
        with temporary.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(records)
        temporary.replace(DATA_FILE)
        return True
    except (OSError, UnicodeError, csv.Error) as error:
        print(f"Could not save: {error}. The requested change was not applied.")
        return False


def read_amount(prompt):
    """Ask for a finite positive amount, rounded to cents."""
    while True:
        try:
            amount = round(float(input(prompt).strip()), 2)
            if math.isfinite(amount) and amount > 0:
                return amount
        except ValueError:
            pass
        print("Enter a positive number, like 10.50, without a dollar sign.")


def add_parlay(records):
    """Collect a pending parlay and keep it only after a successful save."""
    date = input("Date (YYYY-MM-DD): ").strip()
    sportsbook = input("Sportsbook: ").strip()
    description = input("Description: ").strip()
    if not date or not sportsbook or not description:
        print("All three text fields are required.")
        return
    try:
        if datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d") != date:
            raise ValueError
    except ValueError:
        print("Enter a real date in YYYY-MM-DD format.")
        return
    amount = read_amount("Amount bet: ")
    next_id = max([record["id"] for record in records], default=0) + 1
    record = dict(id=next_id, date=date, sportsbook=sportsbook,
                  description=description, amount=amount, status="pending", returned=0.0)
    if save_records(records + [record]):
        records.append(record)
        print(f"Parlay {next_id} added and saved.")


def view_records(records):
    """Print each parlay and distinguish pending bets from settled results."""
    if not records:
        print("No matching parlays.")
    for record in records:
        print("-" * 40)
        print(f'{record["id"]} | {record["date"]} | {record["sportsbook"]}')
        print(record["description"])
        print(f'Bet: ${record["amount"]:.2f} | Status: {record["status"]}')
        if record["status"] != "pending":
            print(f'Returned: ${record["returned"]:.2f}')
            print(f'Profit/loss: ${record["returned"] - record["amount"]:.2f}')


def update_result(records):
    """Find a record by ID and change its status and total cash return."""
    try:
        record_id = int(input("Parlay ID: "))
    except ValueError:
        print("The ID must be a whole number.")
        return
    selected = next((record for record in records if record["id"] == record_id), None)
    if selected is None:
        print("ID not found.")
        return
    status = input("Status (pending/won/lost/void): ").strip().lower()
    if status not in ["pending", "won", "lost", "void"]:
        print("Invalid status.")
        return
    returned = 0.0
    if status == "won":
        returned = read_amount("Total returned INCLUDING original stake: ")
        if returned <= selected["amount"]:
            print("A winning return must exceed the original stake.")
            return
    elif status == "void":
        returned = selected["amount"]
    updated = [record.copy() for record in records]
    for record in updated:
        if record["id"] == record_id:
            record.update(status=status, returned=returned)
    if save_records(updated):
        records[:] = updated
        print("Result updated and saved.")


def calculate_summary(records):
    """Return financial totals; pending bets are excluded from settled totals."""
    wins = sum(record["status"] == "won" for record in records)
    losses = sum(record["status"] == "lost" for record in records)
    settled = [record for record in records if record["status"] != "pending"]
    wagered = sum(record["amount"] for record in settled)
    returned = sum(record["returned"] for record in settled)
    return {"wins": wins, "losses": losses,
            "voids": sum(record["status"] == "void" for record in records),
            "wagered": wagered, "returned": returned, "profit": returned - wagered,
            "pending": sum(record["amount"] for record in records if record["status"] == "pending"),
            "win_percentage": wins / (wins + losses) * 100 if wins + losses else None}


def show_summary(records):
    """Display historical totals, not predictions of future performance."""
    summary = calculate_summary(records)
    print(f'Wins: {summary["wins"]} | Losses: {summary["losses"]} | Voids: {summary["voids"]}')
    for key in ["wagered", "returned", "profit", "pending"]:
        print(f'{key.capitalize()}: ${summary[key]:.2f}')
    rate = summary["win_percentage"]
    print("Win percentage: N/A" if rate is None else f"Win percentage: {rate:.2f}%")


def filter_records(records):
    """Display records matching an exact sportsbook or status, ignoring case."""
    field = input("Filter by sportsbook or status: ").strip().lower()
    if field not in ["sportsbook", "status"]:
        print("Choose sportsbook or status.")
        return
    value = input("Value to match: ").strip().lower()
    matches = [record for record in records if record[field].lower() == value]
    view_records(matches)


def main():
    """Load history and repeat the menu until Exit is selected."""
    records = load_records()
    if records is None:
        return
    while True:
        print("\nLAYTRACKER\n1. Add parlay\n2. View history\n3. Update result\n4. View summary\n5. Exit\n6. Filter history")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_parlay(records)
        elif choice == "2":
            view_records(records)
        elif choice == "3":
            update_result(records)
        elif choice == "4":
            show_summary(records)
        elif choice == "5":
            print("Goodbye. Successful changes are already saved.")
            break
        elif choice == "6":
            filter_records(records)
        else:
            print("Invalid menu choice.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nLayTracker closed.")
