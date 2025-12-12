from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

try:
    driver.get("https://brain.com.ua/")
    print("Открыто!")
    print("TITLE:", driver.title)
except Exception as e:
    print("ОШИБКА:", e)

input("Нажми Enter чтобы закрыть…")
driver.quit()
