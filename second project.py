
from datetime import date
from copy import deepcopy

# Banking rules
MIN_BALANCE = 500
DAILY_LIMIT = 10000

# Initial and current account information
initial_accounts = {}
current_state = {
                 
    "accounts": {},
    "daily_debits": {}
}

# Transaction histories
successful_transactions = []
rejected_transactions = []

transaction_counter = 1


# ---------------- ACCOUNT MANAGEMENT ----------------

def create_account():
    account = input("Enter unique account number: ").strip()

    if account in initial_accounts:
        print("Account already exists!")
        return

    try:
        balance = float(input("Enter initial balance: ₹"))

        if balance < MIN_BALANCE:
            print("Initial balance must be at least ₹", MIN_BALANCE)
            return

        initial_accounts[account] = balance
        current_state["accounts"][account] = balance

        print("Account created successfully!")

    except ValueError:
        print("Invalid balance!")


# ---------------- TRANSACTION VALIDATION ----------------

def apply_transaction(state, transaction):
    operation = transaction["operation"]
    amount = transaction["amount"]
    today = transaction["date"]

    accounts = state["accounts"]
    daily_debits = state["daily_debits"]

    if amount <= 0:
        return False, "Amount must be greater than zero."

    source = transaction.get("source")
    destination = transaction.get("destination")

    # Deposit
    if operation == "DEPOSIT":

        if source not in accounts:
            return False, "Account does not exist."

        accounts[source] += amount
        return True, "Deposit successful."

    # Withdrawal
    elif operation == "WITHDRAW":

        if source not in accounts:
            return False, "Account does not exist."

        balance = accounts[source]

        if balance - amount < MIN_BALANCE:
            return False, "Minimum balance rule violated."

        key = (source, today)
        used = daily_debits.get(key, 0)

        if used + amount > DAILY_LIMIT:
            return False, "Daily withdrawal limit exceeded."

        accounts[source] -= amount
        daily_debits[key] = used + amount

        return True, "Withdrawal successful."

    # Transfer
    elif operation == "TRANSFER":

        if source not in accounts:
            return False, "Source account does not exist."

        if destination not in accounts:
            return False, "Destination account does not exist."

        if source == destination:
            return False, "Cannot transfer to the same account."

        balance = accounts[source]

        if balance - amount < MIN_BALANCE:
            return False, "Minimum balance rule violated."

        key = (source, today)
        used = daily_debits.get(key, 0)

        if used + amount > DAILY_LIMIT:
            return False, "Daily debit limit exceeded."

        accounts[source] -= amount
        accounts[destination] += amount
        daily_debits[key] = used + amount

        return True, "Transfer successful."

    return False, "Unknown transaction operation."


# ---------------- TRANSACTION PROCESSING ----------------

def record_transaction(operation, amount, source,
                       destination=None):

    global transaction_counter

    transaction = {
        "id": f"T{transaction_counter}",
        "operation": operation,
        "amount": amount,
        "source": source,
        "destination": destination,
        "date": date.today().isoformat()
    }

    transaction_counter += 1

    success, message = apply_transaction(
        current_state, transaction
    )

    if success:
        successful_transactions.append(transaction)
        print("\n", transaction["id"], message)
    else:
        rejected_transactions.append({
            "transaction": transaction,
            "reason": message
        })
        print("\nTransaction rejected:", message)


def deposit():
    account = input("Enter account number: ").strip()

    try:
        amount = float(input("Enter deposit amount: ₹"))
        record_transaction("DEPOSIT", amount, account)

    except ValueError:
        print("Invalid amount!")


def withdraw():
    account = input("Enter account number: ").strip()

    try:
        amount = float(input("Enter withdrawal amount: ₹"))
        record_transaction("WITHDRAW", amount, account)

    except ValueError:
        print("Invalid amount!")


def transfer():
    source = input("Enter sender account: ").strip()
    destination = input("Enter receiver account: ").strip()

    try:
        amount = float(input("Enter transfer amount: ₹"))

        record_transaction(
            "TRANSFER", amount, source, destination
        )

    except ValueError:
        print("Invalid amount!")


# ---------------- REPLAY / SELECTIVE ROLLBACK ----------------

def rebuild_state(transactions):
    # Start from original account balances
    new_state = {
        "accounts": deepcopy(initial_accounts),
        "daily_debits": {}
    }

    # Replay transactions in original order
    for transaction in transactions:

        success, message = apply_transaction(
            new_state, transaction
        )

        if not success:
            return None, transaction["id"], message

    return new_state, None, None


def show_dependencies(index):
    selected = successful_transactions[index]

    selected_accounts = {
        selected.get("source"),
        selected.get("destination")
    }

    selected_accounts.discard(None)

    print("\nPotential transaction dependencies:")

    found = False

    for later in successful_transactions[index + 1:]:

        later_accounts = {
            later.get("source"),
            later.get("destination")
        }

        later_accounts.discard(None)

        common = selected_accounts.intersection(
            later_accounts
        )

        if common:
            found = True
            print(
                selected["id"], "may affect",
                later["id"],
                "| Common accounts:", ", ".join(sorted(common))
            )

    if not found:
        print("No later transactions involve the same accounts.")

    print("Note: Shared accounts indicate potential dependencies.")


def selective_rollback(transaction_id):

    global successful_transactions, current_state

    index = -1

    for i, transaction in enumerate(successful_transactions):
        if transaction["id"] == transaction_id:
            index = i
            break

    if index == -1:
        print("Transaction ID not found in successful history.")
        return

    selected = successful_transactions[index]

    print("\nRequested rollback:", transaction_id)

    show_dependencies(index)

    print("\nReversing and replaying transactions...")

    # Remove only the selected transaction.
    # Rebuild from original balances to reverse and replay safely.
    remaining = [
        transaction
        for i, transaction in enumerate(successful_transactions)
        if i != index
    ]

    new_state, failed_id, reason = rebuild_state(remaining)

    if new_state is None:

        print("\nROLLBACK REJECTED!")

        print("Transaction", failed_id, "became invalid.")
        print("Reason:", reason)
        print("Original balances and history are unchanged.")

        rejected_transactions.append({
            "transaction": {
                "id": "ROLLBACK-" + transaction_id,
                "operation": "ROLLBACK",
                "amount": selected["amount"],
                "source": selected.get("source"),
                "destination": selected.get("destination"),
                "date": date.today().isoformat()
            },
            "reason": "Rollback rejected because "
                      + failed_id + " became invalid: " + reason
        })

        return

    # Commit only if every remaining transaction is valid
    current_state = new_state
    successful_transactions = remaining

    print("\nROLLBACK SUCCESSFUL!")
    print(transaction_id, "has been cancelled.")
    print("All remaining transactions were replayed successfully.")


# ---------------- UNDO LATEST TRANSACTION ----------------

def undo_latest():

    if not successful_transactions:
        print("No successful transaction to undo.")
        return

    latest = successful_transactions[-1]

    print("Undoing latest transaction:", latest["id"])

    selective_rollback(latest["id"])


# ---------------- DISPLAY FUNCTIONS ----------------

def show_balances():

    print("\n========== ACCOUNT BALANCES ==========")

    if not current_state["accounts"]:
        print("No accounts available.")

    for account, balance in current_state["accounts"].items():
        print(f"Account {account}: ₹{balance:.2f}")


def show_successful():

    print("\n========== SUCCESSFUL TRANSACTIONS ==========")

    if not successful_transactions:
        print("No successful transactions.")

    for t in successful_transactions:
        print(
            t["id"], "|", t["operation"],
            "| ₹", t["amount"],
            "| Source:", t.get("source"),
            "| Destination:", t.get("destination"),
            "| Date:", t["date"]
        )


def show_rejected():

    print("\n========== REJECTED TRANSACTIONS ==========")

    if not rejected_transactions:
        print("No rejected transactions.")

    for item in rejected_transactions:

        t = item["transaction"]

        print(
            t["id"], "|", t["operation"],
            "| ₹", t["amount"],
            "| Reason:", item["reason"]
        )


def show_all_dependencies():

    print("\n========== TRANSACTION DEPENDENCIES ==========")

    for i, transaction in enumerate(successful_transactions):
        show_dependencies(i)


# ---------------- MAIN MENU ----------------

def main():

    while True:

        print("\n========================================")
        print(" TRANSACTION MANAGEMENT SYSTEM")
        print("========================================")

        print("1. Create Account")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transfer")
        print("5. Undo Latest Transaction")
        print("6. Selective Rollback")
        print("7. Show Account Balances")
        print("8. Successful Transaction History")
        print("9. Rejected Transaction History")
        print("10. Show Transaction Dependencies")
        print("11. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            create_account()

        elif choice == "2":
            deposit()

        elif choice == "3":
            withdraw()

        elif choice == "4":
            transfer()

        elif choice == "5":
            undo_latest()

        elif choice == "6":
            transaction_id = input(
                "Enter transaction ID to cancel (e.g. T2): "
            ).strip().upper()

            selective_rollback(transaction_id)

        elif choice == "7":
            show_balances()

        elif choice == "8":
            show_successful()

        elif choice == "9":
            show_rejected()

        elif choice == "10":
            show_all_dependencies()

        elif choice == "11":
            print("Thank you for using the banking system!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()
