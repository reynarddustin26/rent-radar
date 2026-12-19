import glob
from bs4 import BeautifulSoup

path = sorted(glob.glob("data/alert_*.html"))[0]
soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")

for a in soup.find_all("a", href=True):
    text = " ".join(a.get_text(" ", strip=True).split())
    if text:
        print(text[:120], "->", a["href"][:120])