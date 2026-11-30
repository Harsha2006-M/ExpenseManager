import ast
import operator
import os
import webbrowser
from urllib.parse import quote
from datetime import date, datetime, timedelta
from collections import defaultdict
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout


# ---------------- COLORS ----------------

BLUE = (0.25, 0.65, 1, 1)
LIGHT_BLUE = (0.55, 0.78, 1, 1)
DARK = (0.06, 0.10, 0.18, 1)
CARD = (0.11, 0.19, 0.31, 1)
GREEN = (0.2, 0.9, 0.5, 1)
WHITE = (1, 1, 1, 1)
MUTED = (0.65, 0.75, 0.88, 1)


# ---------------- ICON FONT ----------------

ICON_FONT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "assets",
    "fa-solid-900.ttf"
)


# ---------------- DASHBOARD CARD ----------------

class DashboardCard(ButtonBehavior, BoxLayout):

    def __init__(self, icon_code, title, callback, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "vertical"
        self.padding = 10
        self.spacing = 7
        self.size_hint_y = None
        self.height = 105

        with self.canvas.before:
            Color(*CARD)
            self.background_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[15]
            )

        self.bind(
            pos=self.update_background,
            size=self.update_background
        )

        icon_label = Label(
            text=chr(icon_code),
            font_name=ICON_FONT,
            font_size=29,
            color=LIGHT_BLUE,
            size_hint_y=0.65
        )

        title_label = Label(
            text=title,
            font_size=14,
            bold=True,
            color=WHITE,
            size_hint_y=0.35
        )

        self.add_widget(icon_label)
        self.add_widget(title_label)
        self.bind(on_release=lambda instance: callback())

    def update_background(self, instance, value):
        self.background_rect.pos = instance.pos
        self.background_rect.size = instance.size


# ---------------- SAFE CALCULATOR ----------------

def safe_calculate(expression):

    allowed = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod
    }

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            operation = allowed.get(type(node.op))

            if operation is None:
                raise ValueError("Invalid operator")

            return operation(
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)

            if isinstance(node.op, ast.USub):
                return -value

            if isinstance(node.op, ast.UAdd):
                return value

        raise ValueError("Invalid expression")

    return evaluate(ast.parse(expression, mode="eval"))


# ---------------- MAIN APP ----------------

class ExpenseTrackerApp(App):

    def build(self):

        Window.clearcolor = DARK
        self.title = "Expense Tracker"

        self.layout = BoxLayout(
            orientation="vertical",
            padding=18,
            spacing=12
        )

        self.ensure_data_format()
        self.show_home_screen()

        return self.layout

    # ---------------- DATA MANAGEMENT ----------------

    def ensure_data_format(self):

        try:
            with open("expenses.txt", "r") as file:
                lines = file.readlines()

            updated = []

            for line in lines:
                parts = line.strip().split(",")

                if len(parts) == 2:
                    category, amount = parts

                    updated.append(
                        f"{date.today().isoformat()},"
                        f"{category},{amount}\n"
                    )

                elif len(parts) == 3:
                    updated.append(line)

            with open("expenses.txt", "w") as file:
                file.writelines(updated)

        except FileNotFoundError:
            with open("expenses.txt", "w") as file:
                pass

    def read_expenses(self):

        expenses = []

        try:
            with open("expenses.txt", "r") as file:

                for line in file:
                    parts = line.strip().split(",")

                    if len(parts) != 3:
                        continue

                    try:
                        expenses.append({
                            "date": datetime.strptime(
                                parts[0], "%Y-%m-%d"
                            ).date(),
                            "category": parts[1],
                            "amount": float(parts[2])
                        })

                    except ValueError:
                        continue

        except FileNotFoundError:
            pass

        return expenses

    # ---------------- COMMON UI ----------------

    def clear_screen(self):
        self.layout.clear_widgets()

    def create_label(self, text, size=18, color=LIGHT_BLUE):

        return Label(
            text=text,
            font_size=size,
            color=color,
            size_hint_y=None,
            height=40
        )

    def create_button(self, text, callback):

        button = Button(
            text=text,
            size_hint_y=None,
            height=55,
            background_normal="",
            background_color=BLUE,
            color=WHITE,
            font_size=17,
            bold=True
        )

        button.bind(on_press=callback)

        return button

    def show_message(self, title, message):

        popup = Popup(
            title=title,
            content=Label(
                text=message,
                color=WHITE
            ),
            size_hint=(0.85, 0.35)
        )

        popup.open()

    def add_back_button(self):

        self.layout.add_widget(
            self.create_button(
                "← Back to Dashboard",
                self.show_home_screen
            )
        )

    # ---------------- SHARING ----------------

        # ---------------- SHARING ----------------

    def share_message(self, message):

        whatsapp_url = "https://wa.me/?text=" + quote(message)

        try:
            webbrowser.open(whatsapp_url)

        except Exception as error:
            self.show_message(
                "Sharing Error",
                str(error)
            )

    def share_expense(self, expense):

        message = (
            "MY EXPENSE DETAILS\n\n"
            f"Date: {expense['date'].strftime('%d-%m-%Y')}\n"
            f"Category: {expense['category']}\n"
            f"Amount: Rs. {expense['amount']:.2f}"
        )

        self.share_message(message)

    def share_report(self, title, start_date, end_date):

        expenses = [
            item for item in self.read_expenses()
            if start_date <= item["date"] <= end_date
        ]

        if not expenses:
            self.show_message(
                "No Data",
                "No expenses available to share."
            )
            return

        total = sum(
            item["amount"] for item in expenses
        )

        category_totals = defaultdict(float)

        for expense in expenses:
            category_totals[expense["category"]] += expense["amount"]

        message = (
            f"{title}\n\n"
            f"Period: {start_date.strftime('%d-%m-%Y')} "
            f"to {end_date.strftime('%d-%m-%Y')}\n"
            f"Total Spent: Rs. {total:.2f}\n"
            f"Number of Expenses: {len(expenses)}\n\n"
            "CATEGORY-WISE BREAKDOWN\n"
        )

        for category, amount in sorted(category_totals.items()):

            percentage = (
                (amount / total) * 100 if total else 0
            )

            message += (
                f"\n{category}: Rs. {amount:.2f} "
                f"({percentage:.1f}%)"
            )

        self.share_message(message)

    # ---------------- PDF EXPORT ----------------

    def export_report_pdf(self, title, start_date, end_date):

        expenses = [
            item for item in self.read_expenses()
            if start_date <= item["date"] <= end_date
        ]

        if not expenses:
            self.show_message(
                "No Data",
                "No expenses to export."
            )
            return

        os.makedirs("exports", exist_ok=True)

        filename = (
            title.lower().replace(" ", "_")
            + "_"
            + date.today().isoformat()
            + ".pdf"
        )

        filepath = os.path.join("exports", filename)

        try:
            document = SimpleDocTemplate(
                filepath,
                pagesize=A4
            )

            styles = getSampleStyleSheet()
            story = []

            story.append(
                Paragraph(
                    escape(title),
                    styles["Title"]
                )
            )

            story.append(Spacer(1, 15))

            period = (
                f"Period: {start_date.strftime('%d-%m-%Y')} "
                f"to {end_date.strftime('%d-%m-%Y')}"
            )

            story.append(
                Paragraph(
                    escape(period),
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 15))

            total = sum(
                item["amount"] for item in expenses
            )

            story.append(
                Paragraph(
                    f"Total Expenses: Rs. {total:.2f}",
                    styles["Heading2"]
                )
            )

            story.append(
                Paragraph(
                    f"Number of Expenses: {len(expenses)}",
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 20))

            table_data = [
                ["Date", "Category", "Amount"]
            ]

            for expense in expenses:

                table_data.append([
                    expense["date"].strftime("%d-%m-%Y"),
                    escape(expense["category"]),
                    f"Rs. {expense['amount']:.2f}"
                ])

            expense_table = Table(
                table_data,
                colWidths=[110, 200, 130]
            )

            expense_table.setStyle(
                TableStyle([
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#24476B")
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        colors.white
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.grey
                    ),
                    (
                        "PADDING",
                        (0, 0),
                        (-1, -1),
                        8
                    ),
                    (
                        "ALIGN",
                        (2, 1),
                        (2, -1),
                        "RIGHT"
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            colors.white,
                            colors.HexColor("#EAF2F8")
                        ]
                    )
                ])
            )

            story.append(expense_table)

            document.build(story)

            self.show_message(
                "PDF Export Successful",
                f"PDF saved successfully!\n\n{filepath}"
            )

        except Exception as error:

            self.show_message(
                "PDF Export Error",
                str(error)
            )

    # ---------------- IMAGE EXPORT ----------------

    def export_report_image(self, title, start_date, end_date):

        expenses = [
            item for item in self.read_expenses()
            if start_date <= item["date"] <= end_date
        ]

        if not expenses:
            self.show_message(
                "No Data",
                "No expenses to export."
            )
            return

        os.makedirs("exports", exist_ok=True)

        filename = (
            title.lower().replace(" ", "_")
            + "_"
            + date.today().isoformat()
            + ".png"
        )

        filepath = os.path.join("exports", filename)

        try:
            total = sum(
                item["amount"] for item in expenses
            )

            category_totals = defaultdict(float)

            for expense in expenses:
                category_totals[expense["category"]] += expense["amount"]

            image_width = 900
            line_height = 45

            image_height = (
                300
                + len(expenses) * line_height
                + len(category_totals) * line_height
            )

            image = Image.new(
                "RGB",
                (image_width, image_height),
                "#F1F5F9"
            )

            draw = ImageDraw.Draw(image)

            try:
                title_font = ImageFont.truetype(
                    "arial.ttf", 32
                )

                heading_font = ImageFont.truetype(
                    "arial.ttf", 23
                )

                normal_font = ImageFont.truetype(
                    "arial.ttf", 19
                )

            except OSError:
                title_font = ImageFont.load_default()
                heading_font = ImageFont.load_default()
                normal_font = ImageFont.load_default()

            y = 35

            draw.text(
                (40, y),
                title,
                fill="#17365D",
                font=title_font
            )

            y += 65

            period = (
                f"Period: {start_date.strftime('%d-%m-%Y')} "
                f"to {end_date.strftime('%d-%m-%Y')}"
            )

            draw.text(
                (40, y),
                period,
                fill="#334155",
                font=normal_font
            )

            y += 55

            draw.text(
                (40, y),
                f"Total Expenses: Rs. {total:.2f}",
                fill="#087443",
                font=heading_font
            )

            y += 50

            draw.text(
                (40, y),
                f"Number of Expenses: {len(expenses)}",
                fill="#334155",
                font=normal_font
            )

            y += 65

            draw.text(
                (40, y),
                "EXPENSE DETAILS",
                fill="#17365D",
                font=heading_font
            )

            y += 50

            draw.text(
                (40, y),
                "DATE",
                fill="#2563EB",
                font=normal_font
            )

            draw.text(
                (300, y),
                "CATEGORY",
                fill="#2563EB",
                font=normal_font
            )

            draw.text(
                (650, y),
                "AMOUNT",
                fill="#2563EB",
                font=normal_font
            )

            y += 40

            for expense in expenses:

                draw.text(
                    (40, y),
                    expense["date"].strftime("%d-%m-%Y"),
                    fill="#1E293B",
                    font=normal_font
                )

                draw.text(
                    (300, y),
                    expense["category"][:25],
                    fill="#1E293B",
                    font=normal_font
                )

                draw.text(
                    (650, y),
                    f"Rs. {expense['amount']:.2f}",
                    fill="#1E293B",
                    font=normal_font
                )

                y += line_height

            y += 20

            draw.text(
                (40, y),
                "CATEGORY SUMMARY",
                fill="#17365D",
                font=heading_font
            )

            y += 50

            for category, amount in sorted(category_totals.items()):

                draw.text(
                    (40, y),
                    f"{category}: Rs. {amount:.2f}",
                    fill="#334155",
                    font=normal_font
                )

                y += line_height

            image = image.crop(
                (0, 0, image_width, y + 40)
            )

            image.save(filepath)

            self.show_message(
                "Image Export Successful",
                f"Image saved successfully!\n\n{filepath}"
            )

        except Exception as error:

            self.show_message(
                "Image Export Error",
                str(error)
            )

    # ---------------- DASHBOARD ----------------

    def show_home_screen(self, *args):

        self.clear_screen()

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=70,
            spacing=10
        )

        title_box = BoxLayout(
            orientation="vertical",
            spacing=2
        )

        title_box.add_widget(
            Label(
                text="Expense Tracker",
                font_size=24,
                bold=True,
                color=WHITE,
                halign="left",
                valign="middle",
                text_size=(None, None)
            )
        )

        title_box.add_widget(
            Label(
                text="Manage your money smarter",
                font_size=12,
                color=MUTED,
                halign="left"
            )
        )

        header.add_widget(title_box)

        calculator_button = Button(
            text=chr(0xF1EC),
            font_name=ICON_FONT,
            font_size=27,
            size_hint=(None, None),
            size=(65, 60),
            background_normal="",
            background_color=CARD,
            color=LIGHT_BLUE
        )

        calculator_button.bind(
            on_press=self.show_calculator_screen
        )

        header.add_widget(calculator_button)
        self.layout.add_widget(header)

        expenses = self.read_expenses()

        total = sum(
            item["amount"] for item in expenses
        )

        total_card = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=5,
            size_hint_y=None,
            height=115
        )

        total_card.add_widget(
            Label(
                text="TOTAL EXPENSES",
                color=LIGHT_BLUE,
                font_size=13,
                bold=True,
                halign="left"
            )
        )

        total_card.add_widget(
            Label(
                text=f"Rs. {total:,.2f}",
                color=WHITE,
                font_size=27,
                bold=True,
                halign="left"
            )
        )

        total_card.add_widget(
            Label(
                text=f"{len(expenses)} transactions recorded",
                color=GREEN,
                font_size=12,
                halign="left"
            )
        )

        with total_card.canvas.before:
            Color(*CARD)
            total_card.background_rect = RoundedRectangle(
                pos=total_card.pos,
                size=total_card.size,
                radius=[15]
            )

        total_card.bind(
            pos=self.update_rectangle,
            size=self.update_rectangle
        )

        self.layout.add_widget(total_card)

        self.layout.add_widget(
            self.create_label("QUICK ACTIONS", 15, LIGHT_BLUE)
        )

        scroll = ScrollView(
            do_scroll_x=False
        )

        grid = GridLayout(
            cols=2,
            spacing=12,
            padding=(0, 5),
            size_hint_y=None
        )

        grid.bind(
            minimum_height=grid.setter("height")
        )

        dashboard_items = [
            (0xF055, "Add Expense", self.show_add_screen),
            (0xF543, "View Expenses", self.show_view_screen),
            (0xF555, "Total Expenses", self.show_total_screen),
            (0xF2ED, "Delete Expense", self.show_delete_screen),
            (0xF200, "Category Summary", self.show_category_screen),
            (0xF784, "Weekly Report", self.show_weekly_report),
            (0xF073, "Monthly Report", self.show_monthly_report)
        ]

        for icon_code, title, callback in dashboard_items:

            card = DashboardCard(
                icon_code,
                title,
                callback
            )

            grid.add_widget(card)

        scroll.add_widget(grid)
        self.layout.add_widget(scroll)

        self.layout.add_widget(
            Label(
                text="PERSONAL FINANCE DASHBOARD",
                color=MUTED,
                font_size=10,
                size_hint_y=None,
                height=22
            )
        )

    def update_rectangle(self, instance, value):

        if hasattr(instance, "background_rect"):
            instance.background_rect.pos = instance.pos
            instance.background_rect.size = instance.size

    # ---------------- ADD EXPENSE ----------------

    def show_add_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("ADD EXPENSE", 24, BLUE)
        )

        self.category_input = TextInput(
            hint_text="Enter category",
            multiline=False,
            size_hint_y=None,
            height=50
        )

        self.amount_input = TextInput(
            hint_text="Enter amount",
            multiline=False,
            input_filter="float",
            size_hint_y=None,
            height=50
        )

        self.layout.add_widget(self.category_input)
        self.layout.add_widget(self.amount_input)

        self.layout.add_widget(
            self.create_button(
                "Save Expense",
                self.save_expense
            )
        )

        self.add_back_button()

    def save_expense(self, *args):

        category = self.category_input.text.strip()
        amount = self.amount_input.text.strip()

        if not category or not amount:
            self.show_message(
                "Error",
                "Please fill all fields"
            )
            return

        try:
            amount_value = float(amount)

            if amount_value <= 0:
                self.show_message(
                    "Error",
                    "Amount must be greater than zero"
                )
                return

            with open("expenses.txt", "a") as file:
                file.write(
                    f"{date.today().isoformat()},"
                    f"{category},{amount_value}\n"
                )

            self.show_message(
                "Success",
                "Expense saved successfully!"
            )

            self.show_home_screen()

        except ValueError:
            self.show_message(
                "Error",
                "Enter a valid amount"
            )

    # ---------------- VIEW EXPENSES ----------------

    def show_view_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("EXPENSE STATEMENT", 23, BLUE)
        )

        expenses = sorted(
            self.read_expenses(),
            key=lambda item: item["date"]
        )

        if not expenses:
            self.layout.add_widget(
                self.create_label("No expenses found")
            )
            self.add_back_button()
            return

        scroll = ScrollView()

        table = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=5
        )

        table.bind(
            minimum_height=table.setter("height")
        )

        self.add_table_row(
            table,
            ["NO.", "DATE", "CATEGORY", "AMOUNT", "SHARE"],
            True
        )

        monthly_groups = defaultdict(list)

        for expense in expenses:
            key = (
                expense["date"].year,
                expense["date"].month
            )
            monthly_groups[key].append(expense)

        overall_total = 0
        number = 1

        for month_key, month_expenses in sorted(monthly_groups.items()):

            month_name = datetime(
                month_key[0],
                month_key[1],
                1
            ).strftime("%B %Y")

            self.add_section_heading(
                table,
                month_name
            )

            weekly_groups = defaultdict(list)

            for expense in month_expenses:
                start = expense["date"] - timedelta(
                    days=expense["date"].weekday()
                )
                weekly_groups[start].append(expense)

            monthly_total = 0

            for week_start, week_expenses in sorted(weekly_groups.items()):

                week_end = week_start + timedelta(days=6)

                self.add_section_heading(
                    table,
                    f"Week: {week_start.strftime('%d %b')} - "
                    f"{week_end.strftime('%d %b')}"
                )

                weekly_total = 0

                for expense in week_expenses:

                    self.add_expense_table_row(
                        table,
                        number,
                        expense
                    )

                    number += 1
                    weekly_total += expense["amount"]

                self.add_total_row(
                    table,
                    f"Weekly Total: Rs. {weekly_total:.2f}"
                )

                monthly_total += weekly_total

            self.add_total_row(
                table,
                f"Monthly Total: Rs. {monthly_total:.2f}"
            )

            overall_total += monthly_total

        self.add_section_heading(
            table,
            "OVERALL SUMMARY"
        )

        self.add_total_row(
            table,
            f"Overall Total: Rs. {overall_total:.2f}"
        )

        scroll.add_widget(table)
        self.layout.add_widget(scroll)

        self.add_back_button()

    def add_table_row(self, parent, values, bold=False):

        row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=40,
            spacing=3
        )

        widths = [0.35, 0.85, 0.9, 1.0, 0.55]

        for value, width in zip(values, widths):

            row.add_widget(
                Label(
                    text=value,
                    color=BLUE if bold else WHITE,
                    font_size=10,
                    bold=bold,
                    size_hint_x=width
                )
            )

        parent.add_widget(row)

    def add_expense_table_row(self, parent, number, expense):

        row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=45,
            spacing=3
        )

        values = [
            str(number),
            expense["date"].strftime("%d-%m-%y"),
            expense["category"],
            f"Rs. {expense['amount']:.2f}"
        ]

        widths = [0.35, 0.85, 0.9, 1.0]

        for value, width in zip(values, widths):

            row.add_widget(
                Label(
                    text=value,
                    color=WHITE,
                    font_size=10,
                    size_hint_x=width
                )
            )

        share_button = Button(
            text="Share",
            font_size=10,
            size_hint_x=0.55,
            background_normal="",
            background_color=GREEN,
            color=DARK
        )

        share_button.bind(
            on_press=lambda instance, item=expense:
            self.share_expense(item)
        )

        row.add_widget(share_button)
        parent.add_widget(row)

    def add_section_heading(self, parent, heading):

        parent.add_widget(
            Label(
                text=heading,
                color=LIGHT_BLUE,
                font_size=15,
                bold=True,
                size_hint_y=None,
                height=38
            )
        )

    def add_total_row(self, parent, text):

        parent.add_widget(
            Label(
                text=text,
                color=GREEN,
                font_size=14,
                bold=True,
                size_hint_y=None,
                height=38
            )
        )

    # ---------------- TOTAL EXPENSES ----------------

    def show_total_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("TOTAL EXPENSES", 24, BLUE)
        )

        expenses = self.read_expenses()

        total = sum(
            item["amount"] for item in expenses
        )

        self.layout.add_widget(
            self.create_label(
                f"Rs. {total:.2f}",
                28,
                GREEN
            )
        )

        self.layout.add_widget(
            self.create_label(
                f"Total Records: {len(expenses)}"
            )
        )

        self.add_back_button()

    # ---------------- DELETE EXPENSE ----------------

    def show_delete_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("DELETE EXPENSE", 24, BLUE)
        )

        expenses = self.read_expenses()

        if not expenses:
            self.layout.add_widget(
                self.create_label("No expenses available")
            )
            self.add_back_button()
            return

        self.delete_input = TextInput(
            hint_text="Enter expense number to delete",
            multiline=False,
            input_filter="int",
            size_hint_y=None,
            height=50
        )

        self.layout.add_widget(self.delete_input)

        self.layout.add_widget(
            self.create_button(
                "Delete",
                self.delete_expense
            )
        )

        self.layout.add_widget(
            self.create_label("Expense list:", 16)
        )

        scroll = ScrollView()

        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None
        )

        content.bind(
            minimum_height=content.setter("height")
        )

        for index, expense in enumerate(expenses, start=1):

            content.add_widget(
                Label(
                    text=(
                        f"{index}. {expense['date']} | "
                        f"{expense['category']} | "
                        f"Rs. {expense['amount']:.2f}"
                    ),
                    color=WHITE,
                    size_hint_y=None,
                    height=40,
                    font_size=12
                )
            )

        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        self.add_back_button()

    def delete_expense(self, *args):

        expenses = self.read_expenses()

        try:
            number = int(self.delete_input.text)

            if number < 1 or number > len(expenses):
                self.show_message(
                    "Error",
                    "Invalid expense number"
                )
                return

            deleted = expenses.pop(number - 1)

            with open("expenses.txt", "w") as file:

                for expense in expenses:
                    file.write(
                        f"{expense['date'].isoformat()},"
                        f"{expense['category']},"
                        f"{expense['amount']}\n"
                    )

            self.show_message(
                "Deleted",
                f"{deleted['category']} expense deleted"
            )

            self.show_home_screen()

        except ValueError:
            self.show_message(
                "Error",
                "Enter a valid number"
            )

    # ---------------- CATEGORY SUMMARY ----------------

    def show_category_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("CATEGORY SUMMARY", 24, BLUE)
        )

        expenses = self.read_expenses()

        category_totals = defaultdict(float)

        for expense in expenses:
            category_totals[expense["category"]] += expense["amount"]

        if not category_totals:

            self.layout.add_widget(
                self.create_label("No expenses found")
            )

        else:

            scroll = ScrollView()

            content = BoxLayout(
                orientation="vertical",
                size_hint_y=None,
                spacing=10
            )

            content.bind(
                minimum_height=content.setter("height")
            )

            for category, total in sorted(category_totals.items()):

                content.add_widget(
                    Label(
                        text=f"{category}: Rs. {total:.2f}",
                        color=LIGHT_BLUE,
                        font_size=17,
                        size_hint_y=None,
                        height=45
                    )
                )

            scroll.add_widget(content)
            self.layout.add_widget(scroll)

        self.add_back_button()

    # ---------------- REPORT HELPER ----------------
    
    # ---------------- REPORT HELPER ----------------

    def show_report(self, title, start_date, end_date):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label(title, 24, BLUE)
        )

        self.layout.add_widget(
            self.create_label(
                f"{start_date.strftime('%d-%m-%Y')} to "
                f"{end_date.strftime('%d-%m-%Y')}",
                15
            )
        )

        expenses = [
            item for item in self.read_expenses()
            if start_date <= item["date"] <= end_date
        ]

        if not expenses:

            self.layout.add_widget(
                self.create_label("No expenses in this period")
            )

            self.add_back_button()
            return

        total = sum(
            item["amount"] for item in expenses
        )

        self.layout.add_widget(
            self.create_label(
                f"Total Spent: Rs. {total:.2f}",
                22,
                GREEN
            )
        )

        self.layout.add_widget(
            self.create_label(
                f"Number of Expenses: {len(expenses)}"
            )
        )

        self.layout.add_widget(
            self.create_label(
                "CATEGORY-WISE BREAKDOWN",
                18,
                BLUE
            )
        )

        category_totals = defaultdict(float)

        for expense in expenses:
            category_totals[expense["category"]] += expense["amount"]

        scroll = ScrollView()

        content = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=8
        )

        content.bind(
            minimum_height=content.setter("height")
        )

        for category, amount in sorted(category_totals.items()):

            percentage = (
                (amount / total) * 100 if total else 0
            )

            content.add_widget(
                Label(
                    text=(
                        f"{category}: Rs. {amount:.2f} "
                        f"({percentage:.1f}%)"
                    ),
                    color=LIGHT_BLUE,
                    font_size=16,
                    size_hint_y=None,
                    height=45
                )
            )

        scroll.add_widget(content)
        self.layout.add_widget(scroll)

        # SHARE REPORT BUTTON

        self.layout.add_widget(
            self.create_button(
                "Share Report",
                lambda instance:
                self.share_report(title, start_date, end_date)
            )
        )

        # EXPORT PDF BUTTON

        self.layout.add_widget(
            self.create_button(
                "Export PDF",
                lambda instance:
                self.export_report_pdf(
                    title,
                    start_date,
                    end_date
                )
            )
        )

        # EXPORT IMAGE BUTTON

        self.layout.add_widget(
            self.create_button(
                "Export Image",
                lambda instance:
                self.export_report_image(
                    title,
                    start_date,
                    end_date
                )
            )
        )

        self.add_back_button()


    # ---------------- WEEKLY REPORT ----------------

    def show_weekly_report(self, *args):

        today = date.today()

        week_start = today - timedelta(
            days=today.weekday()
        )

        week_end = week_start + timedelta(days=6)

        self.show_report(
            "WEEKLY EXPENSE REPORT",
            week_start,
            week_end
        )

    # ---------------- MONTHLY REPORT ----------------

    def show_monthly_report(self, *args):

        today = date.today()

        month_start = today.replace(day=1)

        if today.month == 12:
            next_month = date(today.year + 1, 1, 1)
        else:
            next_month = date(
                today.year,
                today.month + 1,
                1
            )

        month_end = next_month - timedelta(days=1)

        self.show_report(
            "MONTHLY EXPENSE REPORT",
            month_start,
            month_end
        )

    # ---------------- CALCULATOR ----------------

    def show_calculator_screen(self, *args):

        self.clear_screen()

        self.layout.add_widget(
            self.create_label("CALCULATOR", 25, BLUE)
        )

        self.calculator_expression = ""

        self.calculator_display = Label(
            text="0",
            font_size=32,
            color=WHITE,
            size_hint_y=None,
            height=85,
            halign="right",
            valign="middle"
        )

        self.calculator_display.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        self.layout.add_widget(
            self.calculator_display
        )

        grid = GridLayout(
            cols=4,
            spacing=8,
            size_hint_y=None
        )

        grid.bind(
            minimum_height=grid.setter("height")
        )

        buttons = [
            "AC", "⌫", "%", "÷",
            "7", "8", "9", "×",
            "4", "5", "6", "−",
            "1", "2", "3", "+",
            "0", ".", "="
        ]

        for button_text in buttons:

            button = Button(
                text=button_text,
                font_size=22,
                bold=True,
                background_normal="",
                background_color=(
                    GREEN if button_text == "="
                    else BLUE if button_text in
                    ["AC", "⌫", "%", "÷", "×", "−", "+"]
                    else CARD
                ),
                color=WHITE,
                size_hint_y=None,
                height=65
            )

            button.bind(
                on_press=lambda instance, value=button_text:
                self.calculator_button_pressed(value)
            )

            grid.add_widget(button)

        self.layout.add_widget(grid)

        self.add_back_button()

    def calculator_button_pressed(self, value):

        if value == "AC":
            self.calculator_expression = ""
            self.update_calculator_display()
            return

        if value == "⌫":
            self.calculator_expression = (
                self.calculator_expression[:-1]
            )
            self.update_calculator_display()
            return

        if value == "=":
            self.calculate_result()
            return

        if value == "%":
            self.convert_to_percentage()
            return

        operator_map = {
            "×": "*",
            "÷": "/",
            "−": "-"
        }

        value = operator_map.get(value, value)

        if value in ["+", "-", "*", "/", "%"]:

            if not self.calculator_expression:

                if value == "-":
                    self.calculator_expression = "-"

                self.update_calculator_display()
                return

            if self.calculator_expression[-1] in "+-*/%":

                self.calculator_expression = (
                    self.calculator_expression[:-1] + value
                )

            else:
                self.calculator_expression += value

        elif value == ".":

            current_number = (
                self.calculator_expression.split("+")[-1]
                .split("-")[-1]
                .split("*")[-1]
                .split("/")[-1]
            )

            if "." not in current_number:
                self.calculator_expression += "."

        else:
            self.calculator_expression += value

        self.update_calculator_display()

    def update_calculator_display(self):

        self.calculator_display.text = (
            self.calculator_expression or "0"
        )

    def calculate_result(self):

        if not self.calculator_expression:
            return

        try:
            expression = self.calculator_expression

            if expression[-1] in "+-*/%":

                self.show_message(
                    "Calculator",
                    "Complete the expression first"
                )
                return

            result = safe_calculate(expression)

            if isinstance(result, float) and result.is_integer():
                result = int(result)

            self.calculator_expression = str(result)

            self.update_calculator_display()

        except ZeroDivisionError:

            self.show_message(
                "Error",
                "Cannot divide by zero"
            )

        except Exception:

            self.show_message(
                "Error",
                "Invalid calculation"
            )

    def convert_to_percentage(self):

        if not self.calculator_expression:
            return

        try:
            result = safe_calculate(
                self.calculator_expression
            ) / 100

            if isinstance(result, float) and result.is_integer():
                result = int(result)

            self.calculator_expression = str(result)

            self.update_calculator_display()

        except Exception:

            self.show_message(
                "Error",
                "Enter a valid number first"
            )


# ---------------- RUN APP ----------------

if __name__ == "__main__":
    ExpenseTrackerApp().run()