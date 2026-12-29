import json
from datetime import date
from read_receipt import client
from prices import price_history, all_products
from dashboard import spending

MODEL = "gpt-6.1-terra"

tools = [
    {
        "type": "function",
        "function": {
            "name": "price_history",
            "description": "Returns every purchase of one product, with the date, the store and the price of one in dollars. Use it for questions about the price of a product.",
            "parameters": {
                "type": "object",
                "properties": {"name": {"type": "string", "description": "Product name, copied from the product list"}},
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "spending",
            "description": "Returns total spending between two dates, also split by category and by store, in dollars. Use it for questions about how much was spent.",
            "parameters": {
                "type": "object",
                "properties": {
                    "start": {"type": "string", "description": "First day, YYYY-MM-DD"},
                    "end": {"type": "string", "description": "Last day, YYYY-MM-DD"},
                },
                "required": ["start", "end"],
            },
        },
    },
]

functions = {"price_history": price_history, "spending": spending}

def ask(question, history=()):
    system = f"""You answer questions about my spending and prices.
Today is {date.today():%A %Y-%m-%d}.
Only use numbers from the tools. If there is no data, say so.
Work out price changes separately for each store. Never compare the first price at one store with the last price at another.
Products: {all_products()}"""
    messages = [{"role": "system", "content": system}, *history, {"role": "user", "content": question}]

    while True:
        response = client.chat.completions.create(model=MODEL, messages=messages, tools=tools, reasoning_effort="none")
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content

        messages.append(message)
        for call in message.tool_calls:
            arguments = json.loads(call.function.arguments)
            print("  (using", call.function.name, arguments, ")")
            result = functions[call.function.name](**arguments)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})

if __name__ == "__main__":
    while True:
        question = input("You: ")
        if question == "quit":
            break
        print("AI:", ask(question))