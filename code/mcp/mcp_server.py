import json
import csv
from tqdm import tqdm
from crawlers.wikimedia import fetch_wikimedia
from crawlers.folkency import fetch_folkency
from crawlers.encykorea import fetch_encykorea
from ollama_api import ask_llm


def run_resources(resources, keyword, wikimedia_limit=5):
    total_steps = 0
    if "wikimedia" in resources:
        total_steps += wikimedia_limit
    if "folkency" in resources:
        total_steps += 1
    if "encykorea" in resources:
        total_steps += 1

    results = {}
    completed = {"folkency": False, "encykorea": False, "wikimedia": 0}

    with tqdm(total=total_steps, desc="전체 프로세스 진행", ncols=80) as pbar:
        # Encykorea
        if "encykorea" in resources:
            try:
                results["encykorea"] = fetch_encykorea(keyword) or {}
                completed["encykorea"] = True
            except Exception as e:
                results["encykorea"] = {"error": str(e)}
            finally:
                pbar.update(1)
                print(f"[{'✓' if completed['encykorea'] else 'x'}] Encykorea 완료")

        # Folkency
        if "folkency" in resources:
            try:
                results["folkency"] = fetch_folkency(keyword) or {}
                completed["folkency"] = True
            except Exception as e:
                results["folkency"] = {"error": str(e)}
            finally:
                pbar.update(1)
                print(f"[{'✓' if completed['folkency'] else 'x'}] Folkency 완료")

        # Wikimedia
        if "wikimedia" in resources:
            results["wikimedia"] = []
            try:
                items = fetch_wikimedia(keyword, limit=wikimedia_limit) or []
                for idx, item in enumerate(items, start=1):
                    results["wikimedia"].append(item)
                    completed["wikimedia"] = idx
                    pbar.update(1)
                    print(f"[ ] Wikimedia 진행 중... ({idx}/{wikimedia_limit})")
                # 부족하면 나머지를 채움
                if len(items) < wikimedia_limit:
                    for idx in range(len(items) + 1, wikimedia_limit + 1):
                        results["wikimedia"].append(
                            {"image_url": None, "alt": None, "description": None}
                        )
                        completed["wikimedia"] = idx
                        pbar.update(1)
                        print(f"[ ] Wikimedia 진행 중... ({idx}/{wikimedia_limit})")
            except Exception as e:
                for idx in range(1, wikimedia_limit + 1):
                    results["wikimedia"].append({"error": str(e)})
                    completed["wikimedia"] = idx
                    pbar.update(1)
                    print(f"[x] Wikimedia 실패 ({idx}/{wikimedia_limit})")

    return results


if __name__ == "__main__":
    user_query = input("질문을 입력하세요: ")

    # LLM에게 어떤 리소스를 쓸지 물어봄
    decision_raw = ask_llm(user_query)
    print("🧠 LLM 결정:", decision_raw)

    try:
        decision = json.loads(decision_raw)
        resources = decision.get("resources", [])
        keyword = decision.get("keyword", "")
        total = decision.get("total", 10)  # 기본값 10
    except Exception as e:
        print("⚠️ LLM 출력 파싱 실패:", e)
        exit()

    # folkency/encykorea는 각각 1장씩 고정
    fixed_count = 0
    if "encykorea" in resources:
        fixed_count += 1
    if "folkency" in resources:
        fixed_count += 1

    # wikimedia = 남은 개수
    wikimedia_limit = max(total - fixed_count, 0)

    result = run_resources(resources, keyword, wikimedia_limit=wikimedia_limit)

    # CSV 저장
    filename = f"{keyword}_mcp_result.csv"
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source", "image_url", "alt_text", "description"])
        for source, data in result.items():
            if isinstance(data, list):  # wikimedia
                for item in data:
                    writer.writerow(
                        [
                            source,
                            (
                                item.get("image_url", "")
                                if isinstance(item, dict)
                                else "N/A"
                            ),
                            item.get("alt", "") if isinstance(item, dict) else "N/A",
                            (
                                item.get("description", "")
                                if isinstance(item, dict)
                                else "N/A"
                            ),
                        ]
                    )
            elif isinstance(data, dict):  # folkency, encykorea
                writer.writerow(
                    [
                        source,
                        data.get("image_url", "") if isinstance(data, dict) else "N/A",
                        data.get("alt", "") if isinstance(data, dict) else "N/A",
                        (
                            data.get("description", "")
                            if isinstance(data, dict)
                            else "N/A"
                        ),
                    ]
                )
            else:  # None이나 알 수 없는 값
                writer.writerow([source, "N/A", "N/A", "N/A"])

    print(f"✅ 결과 CSV 저장 완료: {filename}")
