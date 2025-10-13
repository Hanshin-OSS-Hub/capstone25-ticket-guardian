from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from PIL import Image, ImageOps
import pytesseract
import time

# ====== [1] 브라우저 실행 ======
driver = webdriver.Chrome()
driver.get("http://localhost:8080/TicketTest/login.jsp")

# ====== [2] 캡챠 이미지 로드 대기 ======
try:
    captcha_element = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.TAG_NAME, "img"))
    )
    time.sleep(0.5)  # 이미지 렌더링 대기 (필요 시 조정)
except Exception as e:
    print(f"⚠️ 캡챠 이미지를 찾지 못했습니다: {e}")
    driver.quit()
    exit()

# ====== [3] 스크린샷으로 캡챠 저장 ======
try:
    captcha_element.screenshot("captcha_current.png")
    print("✅ 현재 페이지의 캡챠 이미지 저장 완료: captcha_current.png")
except Exception as e:
    print(f"⚠️ 캡챠 스크린샷 저장 오류: {e}")

# ====== [4] 이미지 전처리 ======
try:
    img = Image.open("captcha_current.png").convert("L")  # 흑백 변환
    img = ImageOps.invert(img)  # 색 반전 (필요 시)
    img = img.point(lambda x: 0 if x < 140 else 255, "1")  # 이진화
    img.save("captcha_processed.png")

    print("🧪 전처리된 캡챠 이미지 저장: captcha_processed.png")

except Exception as e:
    print(f"⚠️ 이미지 전처리 중 오류: {e}")

# ====== [5] OCR 인식 ======
try:
    # ⚙️ Tesseract 설치 경로 지정 (Windows 사용자만)
    # pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    captcha_text = pytesseract.image_to_string(
        img,
        config="--psm 7 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    ).strip()

    print(f"🔍 인식된 캡챠 텍스트: {captcha_text}")

except Exception as e:
    print(f"⚠️ OCR 인식 오류: {e}")
    captcha_text = ""

# ====== [6] 로그인 자동 입력 ======
try:
    # JSP 로그인 폼에 맞게 수정
    driver.find_element(By.NAME, "username").send_keys("고재환")
    driver.find_element(By.NAME, "password").send_keys("1234")
    driver.find_element(By.NAME, "captchaInput").send_keys(captcha_text)
    driver.find_element(By.CLASS_NAME, "btn").click()

    print("🚀 로그인 시도 완료!")

except Exception as e:
    print(f"⚠️ 로그인 자동화 오류: {e}")

# ====== [7] 결과 확인 대기 ======
time.sleep(5)
# driver.quit()
