
expenses = []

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
    print("4. Exit")

    choice = input("Enter your choice: ")

    # Add Expense
    if choice == "1":

        category = input("Enter category: ")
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

            print("Expense added successfully!")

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

    # Exit
    elif choice == "4":

        print("Thank you for using Expense Tracker!")
        break

    else:
        print("Invalid choice! Please select 1 to 4.")
