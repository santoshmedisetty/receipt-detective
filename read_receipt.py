import base64
from dotenv import load_dotenv
from openai import OpenAI
from pathlib import Path
import imagesize

from models import Receipt
from database import save_receipt

load_dotenv()
client = OpenAI()

MIN_SIZE=300

prompt = """
Read this receipt and fill in the form.

Rules:
- All money is in cents, so $4.99 is 499.
- line_total_cents is the full price charged for that line, not the price of one.
- Items sold by weight: use quantity 1 and the price charged for that line.
- Discounts: add them as their own item with a negative price.
- Totals: copy exactly what is printed. Do not calculate or fix them.
- If the subtotal or total is cut off or unreadable, use null. Never guess.
- Only list items you can actually read.
- If no tax is printed, use 0.
- date is the purchase date as YYYY-MM-DD. If no date is printed, use null.
"""

def is_too_small(path):
    width, height = imagesize.get(path)
    return min(width, height) < MIN_SIZE

def read_receipt(path, model="gpt-6.1-terra"):
    with open(path, "rb") as file:
        photo = base64.b64encode(file.read()).decode()

    response = client.chat.completions.parse(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{photo}"}},
            ],
        }],
        response_format=Receipt
    )

    receipt = response.choices[0].message.parsed

    return receipt

if __name__ == "__main__":
    for path in sorted(Path("receipts").glob("*.jp*g")):
        if is_too_small(path):
            print("-----", path.name, "Too small, please retake the photo")
            continue
        receipt = read_receipt(path)
        print("-----", path.name, receipt.store)

        for item in receipt.items:
            print(item.name, item.quantity, item.line_total_in_cents / 100)

        print("Problems:", receipt.check())
        print("Subtotal:", receipt.subtotal_cents)

        if receipt.check() == []:
            save_receipt(receipt, path)
            print("Saved")
        else:
            print("Not saved, please check this receipt")