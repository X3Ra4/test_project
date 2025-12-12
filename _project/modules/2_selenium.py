import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

from modules.load_django import setup_django
setup_django()

from parser2.models import Link, Place


# Safe element lookup with visibility check
def wait_and_find(driver, selector, timeout=10, many=False, description="element"):
    print(f"[DEBUG] Waiting for: {description} ({selector})")

    end = time.time() + timeout
    while time.time() < end:
        elements = driver.find_elements(By.CSS_SELECTOR, selector)
        visible = [e for e in elements if e.is_displayed()]

        if visible:
            print(f"[DEBUG] Found {len(visible)} elements for {description}")
            return visible if many else visible[0]

        time.sleep(0.2)

    print(f"[ERROR] Not found: {description}")
    return [] if many else None


# Main parser logic
def parse_item(driver, query):

    print("\n" + "=" * 70)
    print(f"Parsing query: {query}")
    print("=" * 70)

    print("[STEP] Opening homepage...")
    driver.get("https://brain.com.ua/ukr/")
    time.sleep(1.5)

    # Search input
    search_input = wait_and_find(
        driver,
        "input.quick-search-input",
        description="search input"
    )
    if not search_input:
        print("[ERROR] Search input not found!")
        return None

    search_input.clear()
    search_input.send_keys(query)
    time.sleep(1)
    search_input.send_keys(Keys.ENTER)
    time.sleep(1.5)

    # Product link from results
    product_link = wait_and_find(
        driver,
        ".description-wrapper a",
        description="product link"
    )
    if not product_link:
        print("[ERROR] Product link not found!")
        return None

    item_url = product_link.get_attribute("href")
    print("[STEP] Found product URL:", item_url)

    # Open product page
    driver.get(item_url)
    time.sleep(2)

    print("[STEP] Collecting product data...")

    # Title
    try:
        title_el = wait_and_find(
            driver,
            "h1.main-title, h1.desktop-only-title",
            timeout=10,
            description="product title"
        )
        full_name = title_el.get_attribute("textContent").strip() if title_el else None
    except:
        full_name = None

    print("[DEBUG] full_name:", full_name)

    # Price
    try:
        price_el = wait_and_find(
            driver,
            ".price-wrapper span",
            timeout=5,
            description="price"
        )
        price = price_el.text.strip() if price_el else None
    except:
        price = None

    print("[DEBUG] price:", price)

    # Old price
    try:
        sale_price = driver.find_element(
            By.CSS_SELECTOR,
            ".price-wrapper .old-price span"
        ).text.strip()
    except:
        sale_price = None

    # Images
    try:
        images = [
            img.get_attribute("src")
            for img in driver.find_elements(By.CSS_SELECTOR, "img.br-main-img")
            if img.get_attribute("src")
        ]
    except:
        images = []

    print("[DEBUG] images count:", len(images))

    # Color
    try:
        style = driver.find_element(
            By.CSS_SELECTOR, ".series-color.current .slice"
        ).get_attribute("style")
        color = style.replace("background:", "").replace(";", "").strip()
    except:
        color = None

    # Memory
    try:
        memory = driver.find_element(
            By.CSS_SELECTOR, ".series-characteristic.current a"
        ).text.strip()
    except:
        memory = None

    # Manufacturer
    try:
        manufacturer = driver.find_element(
            By.CSS_SELECTOR,
            "li[itemprop='itemListElement']:nth-child(4) a span"
        ).text.strip()
    except:
        manufacturer = None

    # SKU
    try:
        sku = driver.find_element(By.CSS_SELECTOR, ".code span").text.strip()
    except:
        sku = None

    # Reviews
    try:
        reviews_count = driver.find_element(
            By.CSS_SELECTOR,
            ".br-pp-r span:last-child"
        ).text.strip()
    except:
        reviews_count = None

    # Specifications
    specs = {}
    try:
        rows = driver.find_elements(By.CSS_SELECTOR, ".product-features-table tr")
        for r in rows:
            try:
                key = r.find_element(By.CSS_SELECTOR, "td:nth-child(1)").text.strip()
                val = r.find_element(By.CSS_SELECTOR, "td:nth-child(2)").text.strip()
                specs[key] = val
            except:
                pass
    except:
        pass

    # Save to database
    obj = Place.objects.create(
        url=item_url,
        full_name=full_name,
        color=color,
        memory=memory,
        manufacturer=manufacturer,
        price=price,
        sale_price=sale_price,
        images=images,
        sku=sku,
        reviews_count=reviews_count,
        specifications=specs,
    )

    print(f"[SUCCESS] Saved to DB: Place(id={obj.id})")
    return obj


# Runner
if __name__ == "__main__":
    print("\nStarting Selenium parser...\n")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    for row in Link.objects.all():
        parse_item(driver, row.query)

    driver.quit()
    print("\n[FINISH] Parser completed.\n")
