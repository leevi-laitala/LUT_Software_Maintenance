from pathlib import Path

BASE_DIR = Path(__file__).parent
IMG_DIR = BASE_DIR / "images"
BILL_DIR = BASE_DIR / "bill"
DB_PATH = BASE_DIR / "ims.db"

BUSINESS_NAME = "XYZ-Inventory"
BUSINESS_PHONE = "9899459288"
BUSINESS_ADDR = "Delhi-110053"

FNT_FORM = ("goudy old style", 15)

DEFAULT_DISCOUNT = 0 # Per-item. Percent
DEFAULT_TOTAL_DISCOUNT = 5 # Total bill. Percent

