from pathlib import Path
import gradio as gr
from read_receipt import read_receipt, is_too_small
from database import save_receipt
from products import update_products
from alerts import get_alerts
from chat import ask
from dashboard import summary, spending_by_category, price_chart, tracked_products
from database import connect, save_receipt, save_expense
from read_text import read_text

from typing import get_args
from database import delete_expense
from dashboard import all_expenses
from models import Category
from review import read_photo, save_photo, BLANK

def load_expenses():
    table = all_expenses()
    choices = [(f"{e.date}  {e.store}  ${e.total:.2f}", e.id) for e in table.itertuples()]
    return table.drop(columns="id"), gr.Dropdown(choices=choices, value=None)

def remove(expense_id):
    if expense_id:
        delete_expense(expense_id)
    return load_expenses()

def show_alerts():
    return "\n".join(get_alerts()) or "No alerts yet"

from dashboard import (all_expenses, months, summary, spending_by_category,
                       spending_by_month, price_chart, tracked_products)

def load_dashboard(month):
    choices = ["All"] + months()
    if month not in choices:
        month = "All"
    products = tracked_products()
    first = products[0] if products else None
    return (gr.Dropdown(choices=choices, value=month), summary(month), show_alerts(),
            spending_by_month(), spending_by_category(month),
            gr.Dropdown(choices=products, value=first), price_chart(first))

def show_month(month):
    return summary(month), spending_by_category(month)


def chat(message, history):
    past = [{"role": m["role"], "content": m["content"]} for m in history]
    return ask(message, past)              # which function answers questions?


def add_text(text):
    lines = []
    for e in read_text(text):
        if e.total_cents is None:
            lines.append(f"Not saved, no amount given: {e.store}")
        else:
            save_expense(e)
            lines.append(f"Saved: {e.store}, {e.date}, ${e.total_cents / 100:.2f}, {e.category}")
    return "\n".join(lines) or "I couldn't find an expense in that"

connect().close()   # creates the tables if they don't exist yet

with gr.Blocks(title="Receipt Detective") as app:
    gr.Markdown("# Receipt Detective")

    with gr.Tab("Add receipt"):
        photo = gr.File(label="Receipt photo", file_types=[".jpg", ".jpeg"])
        read_button = gr.Button("1. Read receipt")
        status = gr.Textbox(label="Status")
        with gr.Row():
            store = gr.Textbox(label="Store")
            day = gr.Textbox(label="Date (YYYY-MM-DD)")
            category = gr.Dropdown(label="Category", choices=list(get_args(Category)))
        items = gr.Dataframe(headers=["Item", "Quantity", "Price (minus = discount)"],
                             type="array", interactive=True)
        with gr.Row():
            subtotal = gr.Number(label="Subtotal")
            tax = gr.Number(label="Tax")
            total_box = gr.Number(label="Total")
        save_anyway = gr.Checkbox(label="The paper itself is wrong, save anyway")
        save_button = gr.Button("2. Save", variant="primary")

        fields = [store, day, category, items, subtotal, tax, total_box, save_anyway]
        read_button.click(read_photo, inputs=photo, outputs=[status] + fields)
        save_button.click(save_photo, inputs=[photo] + fields, outputs=status)
        photo.change(lambda: [""] + BLANK, outputs=[status] + fields)

    with gr.Tab("My expenses") as expenses_tab:
        expenses_table = gr.Dataframe(interactive=False)
        chosen = gr.Dropdown(label="Choose an expense to delete")
        delete_button = gr.Button("Delete it", variant="stop")
        expenses_tab.select(load_expenses, outputs=[expenses_table, chosen])
        delete_button.click(remove, inputs=chosen, outputs=[expenses_table, chosen])

    with gr.Tab("Dashboard") as dashboard_tab:
        month = gr.Dropdown(label="Month", choices=["All"], value="All")
        total = gr.Markdown()
        with gr.Row():
            month_plot = gr.BarPlot(x="month", y="spent", title="Spending by month ($)", y_lim=[0, None])
            category_plot = gr.BarPlot(x="category", y="spent", title="Spending by category ($)", y_lim=[0, None])
        alerts_box = gr.Textbox(label="Alerts", lines=5)
        product = gr.Dropdown(label="Product")
        price_plot = gr.BarPlot(x="purchase", y="price", title="Price of one ($)", y_lim=[0, None], x_label_angle=-30)

        boxes = [month, total, alerts_box, month_plot, category_plot, product, price_plot]
        app.load(load_dashboard, inputs=month, outputs=boxes)
        dashboard_tab.select(load_dashboard, inputs=month, outputs=boxes)
        month.change(show_month, inputs=month, outputs=[total, category_plot])
        product.change(price_chart, inputs=product, outputs=price_plot)

    with gr.Tab("Type an expense"):
        note = gr.Textbox(label="What did you spend?", placeholder="Uber 18.50 yesterday, Netflix 20.99 today")
        note_button = gr.Button("Add expense")
        note_status = gr.Textbox(label="Status", lines=4)
        note_button.click(add_text, inputs=note, outputs=note_status)

    with gr.Tab("Chat"):
        gr.ChatInterface(chat)

app.launch()