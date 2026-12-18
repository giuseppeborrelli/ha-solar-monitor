"""Constants for the Solar Monitor integration."""

from datetime import timedelta

DOMAIN = "solar_monitor"

STATUS_PATH = "/status.json"
DEFAULT_PORT = 80
SCAN_INTERVAL = timedelta(seconds=30)
REQUEST_TIMEOUT = 10

MANUFACTURER = "Solar Monitor"

# Sito pubblico: link "Visita" del dispositivo in Home Assistant, alla
# pagina del modello (scelta dal campo "board" di /status.json)
PUBLIC_SITE_URL = "https://www.solarmonitorportal.it"
PRODUCT_PAGES = (
    ("P4", "/Prodotti/Smart10"),
    ("7B", "/Prodotti/Smart7"),
    ("S3-4", "/Prodotti/Smart4"),
    ("4848", "/Prodotti/Smart4"),
)
