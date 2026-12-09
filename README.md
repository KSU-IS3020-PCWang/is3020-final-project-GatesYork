# IS 3020 Final Project

## Student and Project Information

- Student name: Gates York
- GitHub username: GatesYork
- Project title: LayTracker

LayTracker is a Python program that lets users record sports parlays,
update their results, and see their overall profit or loss and win percentage.

## How to Run the Application

1. Open the project folder in PyCharm.
2. Select a Python interpreter. I tested the program with Python 3.14.
3. Open `Main.py` and click the green Run button.
4. Type a menu number in the Run panel and press Enter. Choose `5` to exit.

The program uses Python’s built-in modules, so no extra packages are needed.
Keep the `data` folder next to `Main.py`.

## Major Features

- Add a parlay and mark it as won, lost, void, or pending.
- View saved parlays and filter them by sportsbook or status.
- See the amount bet, total returned, profit or loss, and win percentage.
- Save new records and updates automatically.

Profit or loss is calculated by subtracting the amount wagered from
the amount returned on settled bets. Win percentage uses wins and
losses only. Pending and void bets are excluded from the win percentage.

## Python Concepts Used

The program uses functions to handle tasks like adding records, loading
the CSV, and showing the summary. Each parlay is stored in a dictionary,
and a list holds all the records. Loops keep the menu running and go
through the saved records. If statements handle menu choices and bet
statuses. The program also uses `try` and `except` to handle invalid
inputs and file errors.

## Data Files

`data/parlays.csv` stores the record ID, date, sportsbook, description,
amount bet, status, and total returned. The program loads this file when
it starts. The improved version writes updates to a temporary file
before replacing the saved CSV.

## Testing Summary

In PyCharm, I entered a fictional $10 parlay and marked it as a win with
$50 returned. The summary showed $40 in profit and a 100% win rate for
that one bet. I restarted the basic version and confirmed that the record
was still there. I also checked that an invalid menu choice was rejected.

In the improved version, I confirmed that the same record still loaded
and that filtering by `won` showed the record. I tried adding a parlay
with February 30, and the program rejected the date. The summary still
showed the expected results afterward.

## AI Use

I used ChatGPT to revise my original version of LayTracker and to
guide me through testing. The improved version added date validation,
history filtering, and safer CSV saving.