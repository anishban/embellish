"""Populate the local database with the repository's product test inventory."""
from app import create_app
from services.inventory_import import import_test_inventory

app = create_app()

with app.app_context():
    print(import_test_inventory())
