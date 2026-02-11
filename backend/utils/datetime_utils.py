from datetime import datetime
import pytz

CHILE_TZ = pytz.timezone("America/Santiago")

def utc_to_chile(utc_str: str) -> str:
    utc_dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
    return utc_dt.astimezone(CHILE_TZ).strftime("%Y-%m-%d %H:%M:%S")
