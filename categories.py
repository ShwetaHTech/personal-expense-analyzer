
"""Keyword-based transaction categorization."""

EXPENSE_KEYWORDS = {
    "Grocery": [
        "reliance smart", "grocery", "supermarket",
        "vegetables", "kirana"
    ],
    "Travel": [
        "petrol", "fuel", "bus", "train",
        "taxi", "uber", "ola", "travel"
    ],
    "Food": [
        "swiggy", "zomato", "restaurant",
        "cafe", "food", "hotel"
    ],
    "Shopping": [
        "amazon", "flipkart", "shopping",
        "clothes", "mall"
    ],
    "Medical": [
        "medical", "pharmacy", "hospital",
        "doctor", "medicine"
    ],
    "Bills": [
        "electricity", "mobile recharge",
        "recharge", "water bill", "internet",
        "gas bill"
    ]
}


def categorize_transaction(description, transaction_type):

    if transaction_type == "Credit":
        return "Income"

    description = description.lower().strip()

    for category, keywords in EXPENSE_KEYWORDS.items():

        for keyword in keywords:

            if keyword in description:
                return category

    return "Others"
