import time
import csv
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# 1. 사용자 입력
keyword = input("검색할 단어를 입력하세요 (예: 김치찌개, 불고기): ")

# 검색어 URL 인코딩
encoded_keyword = urllib.parse.quote(keyword)

# EncyKorea 검색 페이지 URL
search_url = f"https://encykorea.aks.ac.kr/Article/Search/{encoded_keyword}"

# 2. 크롬 드라이버 실행
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")  # 창 띄우지 않고 실행
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# 검색 페이지 열기
driver.get(search_url)
time.sleep(2)

# 3. 검색 결과에서 제목 일치 항목 찾기
titles = driver.find_elements(By.CSS_SELECTOR, "div.title strong")

detail_url = None
for t in titles:
    if t.text.strip() == keyword:   # 정확히 일치하는 제목 찾기
        parent_a = t.find_element(By.XPATH, "./ancestor::a")
        detail_url = parent_a.get_attribute("href")
        # 상대경로 → 절대경로 변환
        if detail_url.startswith("/"):
            detail_url = "https://encykorea.aks.ac.kr" + detail_url
        break

if not detail_url:
    print(f"❌ '{keyword}'에 해당하는 항목을 찾지 못했습니다.")
    driver.quit()
    exit()

print("✅ 상세 페이지 URL:", detail_url)

# 4. 상세 페이지 열기
driver.get(detail_url)
time.sleep(2)

# 5. 이미지 URL + alt 추출
try:
    img_elem = driver.find_element(By.CSS_SELECTOR, "div.meta-image img")
    img_url = img_elem.get_attribute("src")
    img_alt = img_elem.get_attribute("alt")
except:
    img_url, img_alt = None, None

# 6. 설명 텍스트 추출
try:
    desc_elem = driver.find_element(By.CSS_SELECTOR, "div.text-detail")
    desc_text = desc_elem.text
except:
    desc_text = None

print("이미지 URL:", img_url)
print("이미지 ALT:", img_alt)
print("설명:", desc_text)

# 7. CSV 저장
filename = f"{keyword}_encykorea.csv"
with open(filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["image_url", "alt_text", "description"])
    writer.writerow([img_url, img_alt, desc_text])

print(f"✅ 크롤링 완료! {filename} 파일이 생성되었습니다.")

driver.quit()
