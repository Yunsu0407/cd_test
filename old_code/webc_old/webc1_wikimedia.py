import time
import csv
import urllib.parse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# 사용자 입력
keyword = input("검색할 단어를 입력하세요 (예: 김밥, 떡볶이): ")
count = int(input("몇 개의 이미지를 크롤링할까요?: "))

# 검색어 URL 인코딩
encoded_keyword = urllib.parse.quote(keyword)
url = f"https://commons.wikimedia.org/w/index.php?search={encoded_keyword}&title=Special%3AMediaSearch&type=image"

# 크롬 드라이버 설정
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

driver.get(url)
time.sleep(2)

# CSV 파일 준비
filename = f"{keyword}_wikimeida.csv"
with open(filename, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["image_url", "alt_text", "description"])  # 헤더

    # 이미지 리스트 가져오기
    links = driver.find_elements(By.CSS_SELECTOR, "a.sdms-image-result")

    for idx, link in enumerate(links[:count]):  # 사용자가 입력한 수량만큼
        img = link.find_element(By.TAG_NAME, "img")
        src = img.get_attribute("src")
        alt = img.get_attribute("alt")

        # 상세보기 열기
        link.click()
        time.sleep(1)

        # 설명 가져오기
        try:
            desc = driver.find_element(By.CSS_SELECTOR, ".sdms-quick-view__description").text
        except:
            desc = ""

        print(f"{idx+1}. 이미지: {src}")
        print(f"   ALT: {alt}")
        print(f"   설명: {desc}\n")

        writer.writerow([src, alt, desc])

driver.quit()
print(f"✅ 크롤링 완료! {filename} 파일이 생성되었습니다.")
