# AI Improvement Record

## Original Development

I chose the idea for LayTracker and set up the project in PyCharm. I only used AI to help formulate the different sections the app should have but wrote the code for this part myself. I ran and tested the basic version in PyCharm before committing it.

## AI Tools Used

I used ChatGPT to write and revise the code for the second version and to walk me through testing the program.

## Improvements Requested

I asked ChatGPT to make an improved version that could check dates, filter the betting history, and save records more safely while still being able to load the CSV from the basic version.

## Changes Accepted

I kept the date check so that users cannot add a parlay with an impossible date. I tested it with 2026-02-30, and the program rejected it and returned to the menu.

I kept the history filter so that users can find records by sportsbook or result. I tested the status filter by entering "won," and my test parlay showed up.

I also kept the change that writes records to a temporary file before replacing the saved CSV. That helps protect the old file if writing the new one fails. I confirmed that the improved version could still load my previously saved parlay.

## Changes Rejected or Revised

I used a simpler version of the code for my first commit because it was easier for me to read and explain.

## What I Learned

I learned that saving to a CSV lets the program load my records again after I close it. I also learned the difference between the total returned and the profit. My test parlay was a $10 bet that returned $50, so the program correctly showed $40 in profit.
