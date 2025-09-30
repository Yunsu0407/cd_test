import time
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager


def fetch_encykorea(keyword: str):
    """EncyKorea에서 keyword와 제목이 정확히 일치할 때만
    이미지(src), alt, meta-title(description)을 가져오기"""
    print(f"[DEBUG] 검색 키워드: {keyword}")

    encoded = urllib.parse.quote(keyword)
    url = f"https://encykorea.aks.ac.kr/Article/Search/{encoded}"
    print(f"[DEBUG] 요청 URL: {url}")

    options = webdriver.ChromeOptions()
    # options.add_argument("--headless=new")  # 디버깅 시엔 주석 처리
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    driver.get(url)
    time.sleep(2)

    # ✅ 제목은 <div class="title"> 전체를 가져오기
    titles = driver.find_elements(By.CSS_SELECTOR, "div.title")
    print(f"[DEBUG] 검색 결과 개수: {len(titles)}")

    detail_url = None
    for idx, t in enumerate(titles, start=1):
        title_text = t.text.strip()  # 예: "백김치", "김치", "열무김치"
        print(f"[DEBUG] #{idx} 전체 제목: '{title_text}'")

        # ✅ 정확히 keyword와 일치할 때만 선택
        if title_text.replace(" ", "") == keyword.replace(" ", ""):
            parent_a = t.find_element(By.XPATH, "./ancestor::a")
            detail_url = parent_a.get_attribute("href")
            if detail_url.startswith("/"):
                detail_url = "https://encykorea.aks.ac.kr" + detail_url
            print(f"[DEBUG] 매칭된 상세 URL: {detail_url}")
            break

    if not detail_url:
        print("[DEBUG] ❌ 정확히 일치하는 항목을 찾지 못했습니다.")
        driver.quit()
        return {
            "image_url": None,
            "alt_text": None,
            "description": None,
        }

    driver.get(detail_url)
    time.sleep(2)

    try:
        img_elem = driver.find_element(By.CSS_SELECTOR, "div.meta-image img")
        img_url = img_elem.get_attribute("src")
        img_alt = img_elem.get_attribute("alt")
        print(f"[DEBUG] 이미지 URL: {img_url}")
        print(f"[DEBUG] 이미지 ALT: {img_alt}")
    except Exception as e:
        img_url, img_alt = None, None
        print(f"[DEBUG] ❌ 이미지 추출 실패: {e}")

    try:
        desc_elem = driver.find_element(By.CSS_SELECTOR, "div.meta-title")
        desc = desc_elem.text.strip()
        print(f"[DEBUG] 설명 텍스트: {desc}")
    except Exception as e:
        desc = None
        print(f"[DEBUG] ❌ 설명 텍스트 추출 실패: {e}")

    driver.quit()
    return {"image_url": img_url, "alt": img_alt, "description": desc}
