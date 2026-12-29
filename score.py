import json
import time
from pathlib import Path
from read_receipt import read_receipt

with open("receipts/answers.json") as file:
    answers = json.load(file)

def score(model):
    start = time.time()
    correct = 0
    total = 0
    invented = 0
    empty = 0
    silent = 0 

    for name, answer in answers.items():
        receipt = read_receipt(Path("receipts") / name, model)
        ai_items = [(i.name.upper(), i.quantity, i.line_total_in_cents) for i in receipt.items]
        expected_items = [(i["name"], i["quantity"], i["line_total_cents"]) for i in answer["items"]]
        is_wrong = sorted(ai_items) != sorted(expected_items)
        passed = receipt.check() == []

        if is_wrong and passed:
            silent = silent + 1
            print("SILENT ERROR:", name, ai_items)

        if ai_items == []:
            empty = empty + 1

        for ai_item in ai_items:
            if ai_item not in expected_items:
                invented = invented+1

        for item in answer["items"]:
            total = total + 1
            expected = (item["name"], item["quantity"], item["line_total_cents"])
            if expected in ai_items:
                correct = correct + 1
            

        seconds = time.time() - start
    print(f"{model}: {correct} / {total}, invented {invented}, silent {silent}, {seconds:.0f}s")

# for model in ["gpt-6-luna", "gpt-4.1-mini", "gpt-4.1"]:
for model in ["gpt-4.1-mini", "gpt-6-luna", "gpt-6.1-terra"]:
    for run in range(3):
        score(model)
