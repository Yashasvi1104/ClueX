# ClueX — Python + Tkinter

A two-player character deduction game built with Python and Tkinter.
30 cartoon characters, 6 attributes, manual card flipping, no timer.

## Run
    python main.py          (needs Python 3.8+; Tkinter is included with the Windows installer)

## Files
| File | Purpose |
|------|---------|
| main.py | Starts the app |
| characters.py | The 30 characters, the 6 categories, YES/NO sentences, data self-check |
| game.py | Game rules/state: secrets, turns, questions, per-player flipped cards, guessing |
| portraits.py | Draws the cartoon faces on a Canvas |
| ui.py | All screens and widgets (menu, selection, board, win screen) |

## Rules summary
1. Each player secretly locks in a character (the computer is passed between turns).
2. On your turn ask ONE question (category -> option). The game answers YES/NO.
3. Flip cards by hand. Click again to restore. Each player has a separate board.
4. Press DONE to end your turn (only unlocked after asking).
5. Press MAKE A FINAL GUESS and click a character: right = you win, wrong = opponent wins.

Notes: bald characters still have a hair colour (shown as stubble/eyebrows) so hair colours stay 10/10/10.