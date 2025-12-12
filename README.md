# test_project

# Brain.com.ua Product Parser

## Project Overview

This project demonstrates three independent web scrapers built with:

- Requests + BeautifulSoup
- Selenium
- Playwright

The target website is https://brain.com.ua.  
Each scraper searches for a product, opens the product page, extracts structured data, saves it to a PostgreSQL database via Django ORM, and allows exporting the data to CSV.

---

## Implemented Parsers

### Requests + BeautifulSoup

- HTTP-based parsing
- Fast and lightweight
- Suitable for static HTML content

### Selenium

- Full browser automation
- Handles JavaScript-rendered content
- Simulates real user behavior

### Playwright

- Modern browser automation
- Faster and more stable than Selenium
- Excellent support for dynamic pages

---

## Parsing Scenario (Selenium & Playwright)

1. Open https://brain.com.ua/
2. Enter search query: **Apple iPhone 15 128GB Black**
3. Click the search button
4. Open the first product from search results
5. Parse product data
6. Print parsed data
7. Save data to PostgreSQL
8. Export data to CSV

---

## Extracted Product Data

- Full product name
- Color
- Memory size
- Manufacturer
- Regular price
- Sale price (if available)
- Product images (list of URLs)
- Product SKU
- Number of reviews
- Screen diagonal
- Screen resolution
- Product specifications (JSON)

---

## Database Models

### Link

- Stores search queries
- Tracks processing status

### Place

- Stores full product data
- Uses PostgreSQL ArrayField for images
- Uses JSONField for specifications

---

## Tech Stack

- Python 3.12
- Django
- PostgreSQL
- Requests
- BeautifulSoup4
- Selenium
- Playwright

---

## How to Run

### Requests parser

```bash
python -m modules/1_requests.py
python -m modules.2_selenium
python -m modules.3_playwright
```
