import json
import os


class Data:
    """Handles data persistence for tracked products."""
    
    def __init__(self):
        self.data_file = "tracked_products.json"

    def load_tracked_products(self):
        """Load tracked products from JSON file."""
        if not os.path.exists(self.data_file):
            return {}
        with open(self.data_file, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}

    def save_tracked_products(self, data):
        """Save tracked products to JSON file."""
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)