import re


class CustomerValidator:

    REQUIRED_FIELDS = ("id", "name", "email", "age")

    def validate(self, row):

        # Check required fields
        for field in self.REQUIRED_FIELDS:
            if not row.get(field) or not row[field].strip():
                raise ValueError(f"{field} is required")

        # Validate customer ID
        try:
            customer_id = int(row["id"])
        except ValueError:
            raise ValueError("Customer ID must be an integer")

        if customer_id <= 0:
            raise ValueError("Customer ID must be positive")

        # Clean customer name
        name = row["name"].strip()

        # Validate email
        email = row["email"].strip().lower()

        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(pattern, email):
            raise ValueError("Invalid email address")

        # Validate age
        try:
            age = int(row["age"])
        except ValueError:
            raise ValueError("Age must be an integer")

        if not 18 <= age <= 100:
            raise ValueError("Age must be between 18 and 100")

        # Return cleaned customer data
        return {
            "id": customer_id,
            "name": name,
            "email": email,
            "age": age
        }