"""User data processing functions for the Robust User Data Importer MVP."""


def read_users(filename):
    """Read non-empty user record lines from the given text file."""
    records = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                cleaned = line.strip()
                if cleaned:
                    records.append(cleaned)
    except FileNotFoundError:
        print(f"Error: File '{filename}' was not found.")
        return None
    except PermissionError:
        print(f"Error: Permission denied while reading '{filename}'.")
        return None
    except OSError as error:
        print(f"Error: Could not read '{filename}': {error}")
        return None

    return records


def validate_user(record):
    """Validate a comma-separated user record and return a user dictionary."""
    parts = record.split(",")
    if len(parts) != 3:
        raise ValueError("Record must have exactly 3 fields: ID, Name, Email.")

    raw_id = parts[0].strip()
    name = parts[1].strip()
    email = parts[2].strip()

    try:
        user_id = int(raw_id)
    except ValueError:
        raise ValueError(f"Invalid User ID '{raw_id}': must be a whole number.")

    if user_id <= 0:
        raise ValueError(f"Invalid User ID '{user_id}': must be positive.")

    if not name:
        raise ValueError("Name cannot be empty.")

    if "@" not in email or " " in email:
        raise ValueError(f"Invalid email format '{email}'.")

    local_part, domain_part = email.split("@", 1)
    if not local_part or "." not in domain_part or domain_part.startswith(".") or domain_part.endswith("."):
        raise ValueError(f"Invalid email format '{email}'.")

    return {
        "id": user_id,
        "name": name,
        "email": email,
    }


def import_users(input_file, output_file):
    """Read, validate, and save valid user records while reporting errors."""
    records = read_users(input_file)
    if records is None:
        return

    if not records:
        print(f"No user records found in '{input_file}'.")
        return

    valid_users = []
    invalid_count = 0

    print("\n--- Processing User Records ---")
    for line_number, record in enumerate(records, start=1):
        try:
            user = validate_user(record)
            valid_users.append(user)
        except ValueError as error:
            invalid_count += 1
            print(f"Invalid record #{line_number} ('{record}'): {error}")

    try:
        with open(output_file, "w", encoding="utf-8") as file:
            for user in valid_users:
                file.write(f"{user['id']},{user['name']},{user['email']}\n")
    except PermissionError:
        print(f"Error: Permission denied while writing to '{output_file}'.")
        return
    except OSError as error:
        print(f"Error: Could not write to '{output_file}': {error}")
        return

    print("\n--- Import Summary ---")
    print(f"Total Valid Records   : {len(valid_users)}")
    print(f"Total Invalid Records : {invalid_count}")
    print(f"Valid records saved to '{output_file}'.")


def display_users(filename):
    """Read and display all successfully imported user records."""
    lines = read_users(filename)
    if lines is None:
        return

    if not lines:
        print(f"No imported user records found in '{filename}'.")
        return

    print("\n--- Imported User Records ---")
    print(f"{'ID':<8} {'Name':<20} {'Email'}")
    print("-" * 55)
    for line in lines:
        parts = line.split(",")
        if len(parts) == 3:
            user_id, name, email = parts[0].strip(), parts[1].strip(), parts[2].strip()
            print(f"{user_id:<8} {name:<20} {email}")
        else:
            print(f"Skipping malformed output line: {line}")
