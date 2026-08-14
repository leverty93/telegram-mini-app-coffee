"""Authoritative catalog and prices — mirrors the MENU list in webapp/index.html.

Prices are trusted only from here, never from the client, so a tampered
request body can't change what an order actually costs.
"""

MENU = {
    "esp": {"name": "Эспрессо", "price": 180},
    "cap": {"name": "Капучино", "price": 260},
    "flat": {"name": "Флэт уайт", "price": 280},
    "ram": {"name": "Раф", "price": 320},
    "matcha": {"name": "Матча латте", "price": 300},
    "coco": {"name": "Какао", "price": 250},
    "crois": {"name": "Круассан", "price": 190},
    "cheese": {"name": "Чизкейк", "price": 260},
}
