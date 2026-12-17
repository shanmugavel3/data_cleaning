import csv
import json
import logging
from pathlib import Path

from validator import CustomerValidator


class DataCleaner:

    def __init__(self, input_file, output_file, log_file):

        self.input_file = Path(input_file)
        self.output_file = Path(output_file)
        self.log_file = Path(log_file)

        self.validator = CustomerValidator()

        self.clean_records = []
        self.customer_ids = set()

        self.total_records = 0
        self.invalid_records = 0

        # Create output and log folders
        self.output_file.parent.mkdir(
            parents=True, exist_ok=True
        )

        self.log_file.parent.mkdir(
            parents=True, exist_ok=True
        )

        # Configure logging
        logging.basicConfig(
            filename=self.log_file,
            filemode="w",
            level=logging.WARNING,
            format="%(levelname)s - %(message)s",
            force=True
        )

    def read_and_clean(self):

        # Reset data for each execution
        self.clean_records.clear()
        self.customer_ids.clear()

        self.total_records = 0
        self.invalid_records = 0

        with open(
            self.input_file,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            # Check required CSV columns
            required = set(self.validator.REQUIRED_FIELDS)
            print(required)
            print(reader.fieldnames)

            if not required.issubset(reader.fieldnames or []):
                raise ValueError("Missing required CSV columns")

            for row in reader:

                self.total_records += 1

                try:
                    # Check malformed rows
                    if None in row:
                        raise ValueError("Unexpected extra columns")

                    # Validate customer record
                    customer = self.validator.validate(row)

                    customer_id = customer["id"]

                    # Check duplicate ID
                    if customer_id in self.customer_ids:
                        raise ValueError("Duplicate customer ID")

                    # Store valid customer
                    self.clean_records.append(customer)

                    # Track customer ID
                    self.customer_ids.add(customer_id)

                except (ValueError, TypeError) as error:

                    self.invalid_records += 1

                    logging.warning(
                        f"Row {reader.line_num} | "
                        f"ID: {row.get('id')} | "
                        f"Reason: {error}"
                    )

        return self.clean_records

    def save_json(self):

        with open(
            self.output_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.clean_records,
                file,
                indent=4,
                ensure_ascii=False
            )

    def validate_json(self):

        try:
            with open(
                self.output_file,
                "r",
                encoding="utf-8"
            ) as file:

                data = json.load(file)

            # Check JSON structure and expected data
            return (
                isinstance(data, list)
                and data == self.clean_records
            )

        except (json.JSONDecodeError, OSError):
            return False

    def display_summary(self):

        print("\nData Cleaning Summary")
        print("------------------------------")

        print("Total Records   :", self.total_records)
        print("Valid Records   :", len(self.clean_records))
        print("Invalid Records :", self.invalid_records)

        print(
            "JSON Validation :",
            "Passed" if self.validate_json() else "Failed"
        )

    def run(self):

        self.read_and_clean()
        self.save_json()
        self.display_summary()