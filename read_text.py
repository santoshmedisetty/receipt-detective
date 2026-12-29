from datetime import date
from models import ExpenseList
from read_receipt import client

def read_text(text):
    prompt = f"""
Turn this note into a list of expenses.

Rules:
- Today is {date.today():%A %Y-%m-%d}. Use it to work out dates like "yesterday". If no date is given, use today.
- date is YYYY-MM-DD.
- Money is in cents, so $45 is 4500. If no amount is given, use null. Never guess
- store is who was paid, such as Uber or Netflix. If it isn't given, use a short description.

Note: {text}
"""
    response = client.chat.completions.parse(
        model="gpt-6.1-terra",
        messages=[{"role": "user", "content": prompt}],
        response_format=ExpenseList,
    )
    return response.choices[0].message.parsed.expenses