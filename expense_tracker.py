
expenses = []

# Load existing expenses
try:
    with open("expenses.txt", "r") as file:
        for line in file:
            category, amount = line.strip().split(",")

            expense = {
                "category": category,
                "amount": float(amount)
            }

            expenses.append(expense)

except FileNotFoundError:
    pass


while True:

    print("\n================================")
    print("     PERSONAL EXPENSE TRACKER")
    print("================================")

    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Calculate Total")
    print("4. Delete Expense")
    print("5. Exit")

    choice = input("Enter your choice: ")

    # Add Expense
    if choice == "1":

        category = input("Enter category: ")

        try:
            amount = float(input("Enter amount: "))

            if amount <= 0:
                print("Invalid amount!")
                print("Please enter a positive amount.")

            else:
                expense = {
                    "category": category,
                    "amount": amount
                }

                expenses.append(expense)

                with open("expenses.txt", "a") as file:
                    file.write(f"{category},{amount}\n")

                print("Expense added successfully!")

        except ValueError:
            print("Invalid input! Please enter numbers only.")

    # View Expenses
    elif choice == "2":

        if len(expenses) == 0:
            print("No expenses found!")

        else:
            print("\nYOUR EXPENSES")

            for expense in expenses:
                print("Category:", expense["category"])
                print("Amount: Rs.", expense["amount"])
                print("-------------------")

    # Calculate Total
    elif choice == "3":

        total = 0

        for expense in expenses:
            total = total + expense["amount"]

        print("Total Expense: Rs.", total)

    # Delete Expense
    elif choice == "4":

        if len(expenses) == 0:
            print("No expenses to delete!")

        else:
            for i, expense in enumerate(expenses):
                print(i + 1, expense["category"], expense["amount"])

            try:
                delete_choice = int(input("Enter expense number to delete: "))

                if 1 <= delete_choice <= len(expenses):
                    deleted = expenses.pop(delete_choice - 1)

                    with open("expenses.txt", "w") as file:
                        for expense in expenses:
                            file.write(
                                f"{expense['category']},{expense['amount']}\n"
                            )

                    print(deleted["category"], "deleted successfully!")

                else:
                    print("Invalid expense number!")

            except ValueError:
                print("Please enter a valid number!")

    # Exit
    elif choice == "5":

        print("Thank you for using Expense Tracker!")
        break

    else:
        print("Invalid choice! Please select 1 to 5.")
