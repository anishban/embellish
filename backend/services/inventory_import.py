"""Idempotent importer for the repository's test inventory CSV."""
import csv
import shutil
from decimal import Decimal, InvalidOperation
from pathlib import Path

from extensions import db
from models import Product, ProductPhoto

BACKEND_DIR = Path(__file__).resolve().parents[1]
TEST_DIR = BACKEND_DIR.parent / 'test'
CSV_PATH = TEST_DIR / 'inventory.csv'
STATIC_PRODUCT_DIR = BACKEND_DIR / 'static' / 'products'


def import_test_inventory():
    """Copy image assets to Flask static storage and import each non-empty CSV row.

    The served photo URL is the import identity: repeating this operation updates
    the matching record rather than creating a duplicate.
    """
    if not CSV_PATH.exists():
        raise FileNotFoundError(f'CSV not found: {CSV_PATH}')

    STATIC_PRODUCT_DIR.mkdir(parents=True, exist_ok=True)
    report = {'imported': 0, 'updated': 0, 'images_associated': 0, 'missing_images': [], 'errors': []}

    with CSV_PATH.open(encoding='utf-8-sig', newline='') as file:
        for line_number, row in enumerate(csv.DictReader(file), start=2):
            if not row.get('Name') or not row.get('Photo'):
                continue
            csv_filename = row['Photo'].strip()
            source = TEST_DIR / csv_filename
            if not source.exists():
                # Test data uses .jpg in the CSV but ships .jpeg files.
                source = TEST_DIR / f'{Path(csv_filename).stem}.jpeg'
            if not source.exists():
                report['missing_images'].append(csv_filename)
                continue
            try:
                price = Decimal(row['Price'].strip())
                if price < 0:
                    raise ValueError('price cannot be negative')
            except (InvalidOperation, ValueError, AttributeError) as error:
                report['errors'].append(f'Line {line_number}: invalid price ({error})')
                continue

            destination = STATIC_PRODUCT_DIR / source.name
            shutil.copy2(source, destination)
            photo_url = f'/static/products/{source.name}'
            photo = ProductPhoto.query.filter_by(photo_url=photo_url).first()
            product = photo.product if photo else None
            if product is None:
                product = Product(name=row['Name'].strip(), type=row['Type'].strip(), description=row['Description'].strip(), price=price, inventory_quantity=1, availability='available')
                product.photos.append(ProductPhoto(photo_url=photo_url, display_order=0))
                db.session.add(product)
                report['imported'] += 1
            else:
                product.name = row['Name'].strip()
                product.type = row['Type'].strip()
                product.description = row['Description'].strip()
                product.price = price
                report['updated'] += 1
            report['images_associated'] += 1
    db.session.commit()
    return report
