"""Constants for the Solar Monitor integration."""

from datetime import timedelta

DOMAIN = "solar_monitor"

STATUS_PATH = "/status.json"
DEFAULT_PORT = 80
SCAN_INTERVAL = timedelta(seconds=30)
REQUEST_TIMEOUT = 10

MANUFACTURER = "Solar Monitor"
