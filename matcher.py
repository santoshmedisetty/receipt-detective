from pydantic import BaseModel
from read_receipt import client

class Match(BaseModel):
    product: str | None

def match_product(name, known):
    prompt = f"""
A receipt says: {name}
Known products: {known}

Which known product is it?
Rules:
- Copy the known product's name exactly.
- The size must be the same. 650 and 650G match, but 300G and 650G do not.
- It must be the same kind of product. Oat milk is not 2% milk. If nothing matches, use null.
"""
    response = client.chat.completions.parse(
        model="gpt-6.1-terra",
        messages=[{"role": "user", "content": prompt}],
        response_format=Match,
    )
    product = response.choices[0].message.parsed.product

    if product not in known:
        return None
    return product

if __name__ == "__main__":

    known = ["GROUND COFFEE 650G", "2% MILK 4L", "WHOLE WHEAT BREAD", "GREEK YOGURT"]

    tests = {
        "GRND COFFEE 650": "GROUND COFFEE 650G",
        "MILK 2% 4 LITRE": "2% MILK 4L",
        "WW BREAD": "WHOLE WHEAT BREAD",
        "OAT MILK 1.75L": None,
        "GROUND COFFEE 300G": None,
    }

    for name, expected in tests.items():
        answer = match_product(name, known)
        print(answer == expected, name, "->", answer)