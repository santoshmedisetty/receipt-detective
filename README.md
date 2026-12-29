# Receipt Detective

Tracks all my spending from receipt photos and typed notes, and tells me when prices go up.

![Dashboard](screenshot.png)

## What it does
- Reads a receipt photo and checks that the numbers add up before saving
- Lets me review and correct a receipt before it is saved
- Turns notes like "Uber 18.50 yesterday" into expenses
- Recognizes the same product under different names
- Shows spending by month and category, and price increases by store
- Answers questions such as "How much did I spend in May?"

## How it works
AI reads the receipts and matches product names. Ordinary code does the maths, so totals don't depend on the AI.

## Results
Five made-up receipts, 26 items, three runs per model.

| Model | Items correct | Invented or misread items | Wrong receipts that passed the check |
|---|---|---|---|
| **gpt-6.1-terra** (used) | **78 / 78** | 0 | 0 |
| gpt-6-luna | 63 / 78 | 0 | 0 |
| gpt-4.1-mini | 63 / 78 | 15 | 0 |

One of the five receipts is blurry on purpose.

## Limits
- The checker can't catch a wrong product name if the price is right. In an earlier run, 454 g butter was read as 450 g and passed.
- Tested on a small set of made-up receipts.
- Photos, notes and chat questions are sent to OpenAI.

## Run it
```
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Add your key to `.env`, then upload the photos in `fake_receipts/`.

## What I learned
- **AI guesses when it can't see.** Given tiny, unreadable photos, the model invented groceries, and one made-up receipt even added up correctly. Telling it not to guess wasn't enough, so the code now rejects small photos before the AI sees them.
- **Let AI read and let code calculate.** The AI copies what is printed, and the code checks that it adds up. If the AI did the maths too, it could hide its own mistakes.
- **Tests can be wrong too.** One model seemed to fail the blurry receipt, but it had read it correctly and only used different capital letters. Now I look at the actual output before trusting a score.
- **One accuracy number isn't enough.** Two models both scored 63 / 78, but one left items out while the other filled in wrong ones. For tracking money, a wrong item is worse than a missing one.