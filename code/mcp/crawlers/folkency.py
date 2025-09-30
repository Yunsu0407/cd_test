import time
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def fetch_folkency(keyword: str):
    """Folkency에서 이미지 + 설명 가져오기"""
    encoded = urllib.parse.quote(keyword)
    url = f"https://folkency.nfm.go.kr/search/{encoded}"

    options = webdriver.ChromeOptions()
    # options.add_argument("--headless=new")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    driver.get(url)
    time.sleep(2)

    titles = driver.find_elements(By.CSS_SELECTOR, "h3.tit")
    detail_url = None
    for h3 in titles:
        if h3.text.strip().replace(" ", "") == keyword:
            parent_a = h3.find_element(By.XPATH, "./ancestor::a")
            detail_url = parent_a.get_attribute("href")
            break
    if not detail_url:
        driver.quit()
        return {"image_url": None, "description": None}  # ✅ None 대신 dict 반환

    driver.get(detail_url)
    try:
        img_elem = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.thumb"))
        )
        img_url = img_elem.get_attribute("data-src")
    except:
        img_url = None
    try:
        desc_elem = driver.find_element(By.CSS_SELECTOR, "p.description")
        desc = desc_elem.text
    except:
        desc = None
    driver.quit()
    return {"image_url": img_url, "description": desc}
