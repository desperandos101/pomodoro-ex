def yes_or_no(prompt):
    """Create a yes or no prompt for the user."""
    while True:
        result = input(prompt+": ").strip().upper()
        if result == 'Y':
            return True
        elif result == 'N':
            return False
        else:
            print("Invalid input.")
            continue

def intput(prompt, default):
    """Create an integer prompt for the user."""
    while True:
        try:
            result = input(prompt+f" (default: {default}): ").strip()
            if not result:
                return default
            return int(result)
        except ValueError:
            print("Invalid input.")
            continue