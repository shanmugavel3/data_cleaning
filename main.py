from pathlib import Path
from cleaner import DataCleaner


def main():

    base_dir = Path(__file__).resolve().parent

    input_file = base_dir /"data"/"customers.csv"

    output_file = base_dir /"output"/"customers.json"

    log_file = base_dir /"logs"/"errors.log"
    print(base_dir)
    print(input_file)
    print(output_file)
    print(log_file)

    try:

        cleaner = DataCleaner(
            input_file,
            output_file,
            log_file
        )

        cleaner.run()

    except FileNotFoundError:
        print("Error: Customer CSV file not found")

    except PermissionError:
        print("Error: Permission denied")

    except ValueError as error:
        print(f"Validation Error: {error}")

    except OSError as error:
        print(f"File Error: {error}")


if __name__ == "__main__":
    main()