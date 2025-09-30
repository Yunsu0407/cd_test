import requests
import json


def ask_llm(user_query: str):
    url = "http://localhost:11434/api/generate"
    headers = {"Content-Type": "application/json"}

    prompt = f"""
    너는 사용자의 요청에 따라 어떤 크롤러 리소스를 호출할지 결정하는 MCP 어시스턴트야.
    리소스 종류는 wikimedia, folkency, encykorea 세 가지야.

    규칙:
    - "대량" 또는 "많이"라는 말이 있으면 wikimedia만 선택
    - "정확" 또는 "신뢰"라는 말이 있으면 folkency와 encykorea를 선택
    - 일반적인 경우 세 가지 wikimedia, folkency 그리고 encykorea를 모두 선택

    추가 규칙:
    - 사용자가 "N장" 이라고 하면 JSON에 "total": N 필드를 추가해.
    - total이 없으면 기본값은 10으로 해.

    출력은 반드시 JSON 형식으로만 답해.
    설명 문구, 코드블록(````), json 태그 등은 절대 붙이지 마라.
    "keyword" 필드는 반드시 사용자가 입력한 검색어를 한글 그대로 넣어야 한다.

    예시:
    {{ "resources": ["wikimedia"], "keyword": "김밥", "total": 20 }}

    사용자 입력: {user_query}
    """

    data = {"model": "mistral", "prompt": prompt}
    response = requests.post(url, headers=headers, data=json.dumps(data), stream=True)

    answer = ""
    for line in response.iter_lines():
        if line:
            res = json.loads(line.decode("utf-8"))
            if "response" in res:
                answer += res["response"]
    return answer.strip()
