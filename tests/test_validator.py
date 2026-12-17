import unittest
import tempfile
import json
from pathlib import Path

from validator import CustomerValidator
from cleaner import DataCleaner


class TestCustomerValidator(unittest.TestCase):

    def setUp(self):

        self.validator = CustomerValidator()

        self.customer = {
            "id": "101",
            "name": "Ravi",
            "email": "ravi@gmail.com",
            "age": "25"
        }

    def test_valid_customer(self):

        result = self.validator.validate(self.customer)

        self.assertEqual(result["id"], 101)
        self.assertEqual(result["name"], "Ravi")
        self.assertEqual(result["age"], 25)

    def test_invalid_email(self):

        self.customer["email"] = "invalidemail"

        with self.assertRaises(ValueError):
            self.validator.validate(self.customer)

    def test_missing_name(self):

        self.customer["name"] = ""

        with self.assertRaises(ValueError):
            self.validator.validate(self.customer)

    def test_negative_age(self):

        self.customer["age"] = "-5"

        with self.assertRaises(ValueError):
            self.validator.validate(self.customer)

    def test_invalid_age_type(self):

        self.customer["age"] = "abc"

        with self.assertRaises(ValueError):
            self.validator.validate(self.customer)

    def test_invalid_customer_id(self):

        self.customer["id"] = "-101"

        with self.assertRaises(ValueError):
            self.validator.validate(self.customer)

    def test_whitespace_cleaning(self):

        self.customer["name"] = " Ravi "

        result = self.validator.validate(self.customer)

        self.assertEqual(result["name"], "Ravi")

    def test_email_normalization(self):

        self.customer["email"] = "RAVI@GMAIL.COM"

        result = self.validator.validate(self.customer)

        self.assertEqual(
            result["email"],
            "ravi@gmail.com"
        )


class TestDataCleaner(unittest.TestCase):

    def test_cleaning_and_json_output(self):

        with tempfile.TemporaryDirectory() as folder:

            base = Path(folder)

            input_file = base / "customers.csv"
            output_file = base / "customers.json"
            log_file = base / "errors.log"

            input_file.write_text(
                "id,name,email,age\n"
                "101,Ravi,ravi@gmail.com,25\n"
                "102,Kumar,invalidemail,30\n"
                "101,Ravi,ravi@gmail.com,25\n"
                "103,Priya,priya@gmail.com,28\n",
                encoding="utf-8"
            )

            cleaner = DataCleaner(
                input_file,
                output_file,
                log_file
            )

            try:

                cleaner.read_and_clean()
                cleaner.save_json()

                self.assertEqual(cleaner.total_records, 4)
                self.assertEqual(len(cleaner.clean_records), 2)
                self.assertEqual(cleaner.invalid_records, 2)

                self.assertTrue(cleaner.validate_json())

                with open(output_file, encoding="utf-8") as file:
                    data = json.load(file)

                self.assertEqual(
                    [record["id"] for record in data],
                    [101, 103]
                )

                log_content = log_file.read_text(
                    encoding="utf-8"
                )

                self.assertIn(
                    "Invalid email address",
                    log_content
                )

                self.assertIn(
                    "Duplicate customer ID",
                    log_content
                )

            finally:
                import logging
                logging.shutdown()


if __name__ == "__main__":
    unittest.main()