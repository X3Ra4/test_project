"""
Brain Product Parser (Requests + BeautifulSoup)

Flow:
- Take URL from Link model (status='New')
- Parse product page HTML
- Save result into Place model
- Print all parsed fields
"""

from load_django import setup_django
setup_django()

from parser1.models import Link, Place

import requests
from bs4 import BeautifulSoup
import re


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/129.0 Safari/537.36"
    ),
    "Accept-Language": "uk-UA,uk;q=0.9,en;q=0.7",
}


def clean_text(value: str | None) -> str | None:
    """Normalize spaces and remove extra line breaks."""
    if not value:
        return None
    return re.sub(r"\s+", " ", value).strip()


def extract_color_and_memory_from_title(title: str | None):
    """Extract memory (e.g. 256GB) and color from product title."""
    if not title:
        return None, None

    memory = None
    color = None

    m_mem = re.search(r"(\d+\s?GB)", title, flags=re.IGNORECASE)
    if m_mem:
        memory = m_mem.group(1).replace(" ", "")

    if memory:
        after = title.split(memory, 1)[-1]
        m_color = re.search(r"([^\(]+)", after)
        if m_color:
            color = clean_text(m_color.group(1))

    return color, memory


def parse_sku_from_text(text: str) -> str | None:
    """Extract SKU from page text."""
    patterns = [
        r"Код товара[:\s]+(\d+)",
        r"Артикул[:\s]+(\d+)",
        r"Код товару[:\s]+(\d+)",
    ]
    for pattern in patterns:
        m = re.search(pattern, text)
        if m:
            return m.group(1)
    return None


def parse_reviews_count(text: str) -> int | None:
    """Extract number of reviews."""
    m = re.search(
        r"(\d+)\s*(відгук|відгуки|відгуків|отзыв|отзыва|отзывов)",
        text,
        re.IGNORECASE,
    )
    if not m:
        return None
    try:
        return int(m.group(1))
    except ValueError:
        return None


def parse_screen_params(text: str):
    """Extract screen diagonal and resolution."""
    diagonal = None
    resolution = None

    diag_patterns = [
        r"Діагональ екрана[:\s]+([\d.,]+)",
        r"Диагональ экрана[:\s]+([\d.,]+)",
    ]
    for p in diag_patterns:
        m = re.search(p, text)
        if m:
            diagonal = m.group(1).replace(",", ".")
            break

    res_patterns = [
        r"Роздільна здатність дисплея[:\s]+(\d+\s*[x×]\s*\d+)",
        r"Разрешение дисплея[:\s]+(\d+\s*[x×]\s*\d+)",
    ]
    for p in res_patterns:
        m = re.search(p, text)
        if m:
            resolution = (
                m.group(1).replace("×", "x").replace(" ", "")
            )
            break

    return diagonal, resolution


def parse_specs_table(soup: BeautifulSoup) -> dict:
    """Extract key-value specification table from product page."""
    specs = {}
    tables = soup.find_all("table")

    for table in tables:
        rows = table.find_all("tr")
        for row in rows:
            cells = row.find_all(["td", "th"])
            if len(cells) < 2:
                continue
            name = clean_text(cells[0].get_text())
            value = clean_text(cells[1].get_text())
            if name and value:
                specs[name] = value

    return specs


def parse_images(soup: BeautifulSoup) -> list[str]:
    """Extract all product image URLs."""
    images = []

    for img in soup.find_all("img"):
        src = (img.get("src") or "").strip()
        if not src:
            continue

        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            src = "https://brain.com.ua" + src

        if "prod_img" in src or "prod_files/desc" in src:
            images.append(src)

    seen = set()
    result = []
    for url in images:
        if url not in seen:
            seen.add(url)
            result.append(url)

    return result


def parse_product_page(url: str) -> dict:
    """Main HTML product parser."""
    print(f"\nParsing: {url}")
    print("-" * 60)

    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    full_text = soup.get_text(" ", strip=True)

    data = {
        "link": url,
        "full_name": None,
        "color": None,
        "memory": None,
        "manufacturer": None,
        "price": None,
        "sale_price": None,
        "images": [],
        "sku": None,
        "reviews_count": None,
        "screen_diagonal": None,
        "screen_resolution": None,
        "specifications": {},
    }

    # Title
    h1 = soup.find("h1")
    if h1:
        data["full_name"] = clean_text(h1.get_text())

    # Color + memory
    data["color"], data["memory"] = extract_color_and_memory_from_title(
        data["full_name"]
    )

    # Manufacturer (simple logic)
    if "Apple" in (data["full_name"] or ""):
        data["manufacturer"] = "Apple"

    # Price (fallback text scan)
    price_block = soup.find(string=re.compile(r"грн"))
    if price_block:
        m_price = re.search(r"(\d[\d\s]+)\s*грн", price_block)
        if m_price:
            data["price"] = clean_text(m_price.group(1))

    # Images
    data["images"] = parse_images(soup)

    # SKU
    data["sku"] = parse_sku_from_text(full_text)

    # Reviews
    data["reviews_count"] = parse_reviews_count(full_text)

    # Specs table
    data["specifications"] = parse_specs_table(soup)

    # Screen params
    diag, res = parse_screen_params(full_text)
    data["screen_diagonal"] = diag
    data["screen_resolution"] = res

    # Print result
    for key, value in data.items():
        print("=" * 50)
        print(f"{key}: {value}")

    return data


def save_to_db(product_data: dict):
    """Insert or update product in DB."""
    obj, created = Place.objects.update_or_create(
        link=product_data["link"],
        defaults={
            "full_name": product_data["full_name"],
            "color": product_data["color"],
            "memory": product_data["memory"],
            "manufacturer": product_data["manufacturer"],
            "price": product_data["price"],
            "sale_price": product_data["sale_price"],
            "images": product_data["images"],
            "sku": product_data["sku"],
            "reviews_count": product_data["reviews_count"],
            "screen_diagonal": product_data["screen_diagonal"],
            "screen_resolution": product_data["screen_resolution"],
            "specifications": product_data["specifications"],
        },
    )

    if created:
        print("[SUCCESS] Created new Place record.")
    else:
        print("[SUCCESS] Updated existing Place record.")


def main():
    links = Link.objects.filter(status="New").order_by("id")

    if not links.exists():
        print("No links with status 'New'.")
        return

    for item in links:
        url = item.link
        try:
            data = parse_product_page(url)
            save_to_db(data)
            item.status = "Done"
            item.save()
        except Exception as e:
            print(f"[ERROR] {url}: {e}")


if __name__ == "__main__":
    main()
