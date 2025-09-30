import time
import csv
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# 1. 사용자 입력
keyword = input("검색할 단어를 입력하세요 (예: 김밥, 떡볶이): ")

# 검색어 URL 인코딩
encoded_keyword = urllib.parse.quote(keyword)

# Folkency 검색 페이지 URL
search_url = f"https://folkency.nfm.go.kr/search/{encoded_keyword}"

# 크롬 드라이버 실행
options = webdriver.ChromeOptions()
# options.add_argument("--headless=new")  # 창 안 띄우지 않고 실행
driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()), options=options
)

# 2. 검색 페이지 열기
driver.get(search_url)
time.sleep(2)

# 3. 검색 결과에서 h3.tit 태그 찾기
titles = driver.find_elements(By.CSS_SELECTOR, "h3.tit")

detail_url = None
for h3 in titles:
    title_text = h3.text.strip().replace(" ", "")  # "김 밥" → "김밥"
    if title_text == keyword:
        # h3의 상위 <a> 태그 찾기
        parent_a = h3.find_element(By.XPATH, "./ancestor::a")
        detail_url = parent_a.get_attribute("href")
        break

if not detail_url:
    print(f"❌ '{keyword}'에 해당하는 정확한 항목을 찾지 못했습니다.")
    driver.quit()
    exit()

print("✅ 상세 페이지 URL:", detail_url)

# 4. 상세 페이지로 이동
driver.get(detail_url)

# 5. 이미지 주소(data-src) 가져오기
try:
    img_elem = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.thumb"))
    )
    img_url = img_elem.get_attribute("data-src")
except:
    img_url = None

# 6. 설명 텍스트(p.description) 가져오기
try:
    desc_elem = driver.find_element(By.CSS_SELECTOR, "p.description")
    desc_text = desc_elem.text
except:
    desc_text = None

print("이미지 주소:", img_url)
print("설명:", desc_text)

# 7. CSV 저장
filename = f"{keyword}_folkency.csv"
with open(filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["image_url", "keyword", "description"])
    writer.writerow([img_url, keyword, desc_text])

print(f"✅ 크롤링 완료! {filename} 파일이 생성되었습니다.")

driver.quit()
