import glob
from rent_radar.sources import parse_domain_alert

for path in sorted(glob.glob("data/alert_*.html")):
    for l in parse_domain_alert(open(path, encoding="utf-8").read()):
        print(l.price_text, "|", l.address, "|", l.bedrooms, "bed", l.bathrooms, "bath", l.parking, "car")