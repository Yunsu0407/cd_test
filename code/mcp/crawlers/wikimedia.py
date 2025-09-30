import time
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager


def fetch_wikimedia(keyword: str, limit: int = 3):
    """Wikimedia에서 이미지 + alt + description 가져오기"""
    encoded = urllib.parse.quote(keyword)
    url = f"https://commons.wikimedia.org/w/index.php?search={encoded}&title=Special%3AMediaSearch&type=image"

    options = webdriver.ChromeOptions()
    # options.add_argument("--headless=new")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    driver.get(url)
    time.sleep(2)

    results = []
    links = driver.find_elements(By.CSS_SELECTOR, "a.sdms-image-result")

    for link in links[:limit]:
        img = link.find_element(By.TAG_NAME, "img")
        src = img.get_attribute("src")
        alt = img.get_attribute("alt")
        link.click()
        time.sleep(1)
        try:
            desc = driver.find_element(
                By.CSS_SELECTOR, ".sdms-quick-view__description"
            ).text
        except:
            desc = ""
        results.append({"image_url": src, "alt": alt, "description": desc})
    driver.quit()
    return results
