from playwright.sync_api import sync_playwright
import re

QUERY = "Apple iPhone 15 128GB Black"
BASE_URL = "https://brain.com.ua/ukr/"


def extract_color_and_memory(title: str):
    if not title:
        return None, None

    memory = None
    color = None

    m_mem = re.search(r"(\d+\s?GB)", title, re.I)
    if m_mem:
        memory = m_mem.group(1).replace(" ", "")

    if memory:
        after = title.split(memory, 1)[-1]
        m_color = re.search(r"([A-Za-z\s]+)", after)
        if m_color:
            color = m_color.group(1).strip()

    return color, memory


def parse_item(page, query: str):
    print("\n" + "-" * 70)
    print(f"Parsing query: {query}")
    print("-" * 70)

    page.goto(BASE_URL)
    page.wait_for_load_state("domcontentloaded")

    search_input = page.locator("input.quick-search-input").nth(1)
    search_input.fill(query, force=True)
    search_input.press("Enter")

    product_link = page.locator(
        ".product-wrapper a[href*='Mobilniy_telefon_Apple_iPhone_15']"
    ).first

    product_link.wait_for(state="visible", timeout=20000)
    product_link.click()

    page.wait_for_load_state("domcontentloaded")

    try:
        full_name = page.locator("h1.main-title").inner_text().strip()
    except:
        full_name = None

    try:
        price = page.locator(".price-wrapper span").first.inner_text().strip()
    except:
        price = None

    images = []
    for img in page.locator("img.br-main-img").all():
        src = img.get_attribute("src")
        if src:
            images.append(src)

    color, memory = extract_color_and_memory(full_name)

    manufacturer = "Apple"

    print("\nRESULT:")
    print("Full name:", full_name)
    print("Price:", price)
    print("Memory:", memory)
    print("Color:", color)
    print("Manufacturer:", manufacturer)
    print("Images:", images)


def main():
    print("\nStarting Playwright parser...\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        parse_item(page, QUERY)

        browser.close()

    print("\n[FINISH] Parser completed.\n")


if __name__ == "__main__":
    main()
