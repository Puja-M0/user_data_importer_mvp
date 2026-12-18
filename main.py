"""CLI entry point for the Robust User Data Importer MVP."""

from core.cart import display_users, import_users

INPUT_FILE = "data/users.txt"
OUTPUT_FILE = "output/imported_users.txt"


def main():
    """Run the interactive terminal menu loop."""
    while True:
        print("\n=== Robust User Data Importer ===")
        print("1. Import User Data")
        print("2. View Imported Users")
        print("3. Exit")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":
            import_users(INPUT_FILE, OUTPUT_FILE)
        elif choice == "2":
            display_users(OUTPUT_FILE)
        elif choice == "3":
            print("Exiting Robust User Data Importer. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
