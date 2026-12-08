import csv
import math
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "parlays.csv"
FIELDS = ["id", "date", "sportsbook", "description", "amount",
          "status", "returned"]


def load_records():
    """Read the saved CSV into a list of dictionaries."""
    records = []
    try:
        with DATA_FILE.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != FIELDS:
                raise ValueError("Unexpected CSV columns.")
            for record in reader:
                record["id"] = int(record["id"])
                record["amount"] = float(record["amount"])
                record["returned"] = float(record["returned"])
                records.append(record)
    except FileNotFoundError:
        return records
    return records


def save_records(records):
    """Write the list of records to the CSV file."""
    DATA_FILE.parent.mkdir(exist_ok=True)
    with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)


def read_amount(prompt):
    """Ask for a positive dollar amount until the input is valid."""
    while True:
        try:
            amount = round(float(input(prompt)), 2)
            if math.isfinite(amount) and amount > 0:
                return amount
        except ValueError:
            pass
        print("Enter a positive number, like 10.50.")


def add_parlay(records):
    """Add a parlay with a new ID and a pending result."""
    date = input("Date (YYYY-MM-DD): ").strip()
    sportsbook = input("Sportsbook: ").strip()
    description = input("Description: ").strip()
    if not date or not sportsbook or not description:
        print("Please fill in all three fields.")
        return

    amount = read_amount("Amount bet: ")
    next_id = 1
    for record in records:
        if record["id"] >= next_id:
            next_id = record["id"] + 1

    new_record = {
        "id": next_id,
        "date": date,
        "sportsbook": sportsbook,
        "description": description,
        "amount": amount,
        "status": "pending",
        "returned": 0.0,
    }
    save_records(records + [new_record])
    records.append(new_record)
    print(f"Parlay {next_id} saved.")


def view_records(records):
    """Show all saved parlays and their results."""
    if not records:
        print("No parlays recorded yet.")
    for record in records:
        print(f'{record["id"]}. {record["date"]} | {record["sportsbook"]} | '
              f'{record["description"]}')
        print(f'Bet: ${record["amount"]:.2f} | Status: {record["status"]} | '
              f'Returned: ${record["returned"]:.2f}')


def update_result(records):
    """Find a parlay by ID and save its result."""
    try:
        record_id = int(input("Parlay ID: "))
    except ValueError:
        print("Enter a whole number for the ID.")
        return

    for index in range(len(records)):
        record = records[index]
        if record["id"] == record_id:
            status = input("Result (won/lost/void/pending): ").strip().lower()
            if status not in ["won", "lost", "void", "pending"]:
                print("Invalid result.")
                return

            returned = 0.0
            if status == "won":
                returned = read_amount("Total returned, including your stake: ")
                if returned <= record["amount"]:
                    print("A winning return must be greater than your stake.")
                    return
            elif status == "void":
                returned = record["amount"]

            # Save a copy first so the list stays accurate if writing fails.
            updated = records.copy()
            updated[index] = record.copy()
            updated[index]["status"] = status
            updated[index]["returned"] = returned
            save_records(updated)
            records[index] = updated[index]
            print("Result saved.")
            return

    print("That parlay ID was not found.")


def show_summary(records):
    """Show the win rate and profit or loss from settled bets."""
    wins = 0
    losses = 0
    voids = 0
    pending = 0.0
    wagered = 0.0
    returned = 0.0

    for record in records:
        status = record["status"]
        if status == "pending":
            pending += record["amount"]
        else:
            wagered += record["amount"]
            returned += record["returned"]
            if status == "won":
                wins += 1
            elif status == "lost":
                losses += 1
            elif status == "void":
                voids += 1

    print(f"Wins: {wins} | Losses: {losses} | Voids: {voids}")
    print(f"Settled stakes: ${wagered:.2f}")
    print(f"Total returned: ${returned:.2f}")
    print(f"Profit/loss: ${returned - wagered:.2f}")
    print(f"Pending stakes: ${pending:.2f}")

    # Pending and void bets are left out of the win rate.
    if wins + losses > 0:
        print(f"Win percentage: {wins / (wins + losses) * 100:.2f}%")
    else:
        print("Win percentage: N/A")


def main():
    """Load records and run the menu until the user exits."""
    try:
        records = load_records()
    except (OSError, ValueError, TypeError, csv.Error) as error:
        print(f"Could not load history: {error}")
        return

    while True:
        print("\nLAYTRACKER")
        print("1. Add parlay\n2. View history\n3. Update result")
        print("4. View summary\n5. Exit")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                add_parlay(records)
            elif choice == "2":
                view_records(records)
            elif choice == "3":
                update_result(records)
            elif choice == "4":
                show_summary(records)
            elif choice == "5":
                print("Goodbye.")
                break
            else:
                print("Choose a number from 1 through 5.")
        except (OSError, csv.Error) as error:
            print(f"Could not save the change: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nLayTracker closed.")
