import torch
from PIL import Image
from transformers import AutoProcessor, AutoModel
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# GPU 사용 설정 (가능한 경우)
device = "cuda" if torch.cuda.is_available() else "cpu"

# 🌟 핵심 모델 로드 (카카오브레인 KoCLIP)
# 이 모델은 Score A와 Score B의 기반이 됩니다.
model_name = "kakaobrain/kor-roberta-clip-vit-l-14"
processor = AutoProcessor.from_pretrained(model_name)
clip_model = AutoModel.from_pretrained(model_name).to(device)

print("✅ 기본 설정 및 CLIP 모델 로드 완료!")


### 2단계: Score A - 코사인 유사도 (의미 일치도) 점수 계산
# 가장 기본적이면서 중요한 점수입니다. 이미지와 텍스트의 의미가 얼마나 일치하는지 0과 1 사이의 값으로 나타냅니다.
def get_cosine_similarity_score(image, text):
    """이미지와 텍스트의 코사인 유사도(CLIP Score)를 계산합니다."""
    # 이미지와 텍스트를 모델이 이해할 수 있는 형태로 전처리
    inputs = processor(text=[text], images=image, return_tensors="pt", padding=True).to(
        device
    )

    # 모델을 통해 이미지와 텍스트의 특징(벡터) 추출
    with torch.no_grad():
        outputs = clip_model(**inputs)
        image_embed = outputs.image_embeds
        text_embed = outputs.text_embeds

    # 코사인 유사도 계산
    # .cpu().numpy()를 통해 GPU의 텐서를 CPU의 numpy 배열로 변환
    similarity_score = cosine_similarity(
        image_embed.cpu().numpy(), text_embed.cpu().numpy()
    )[0][0]

    return similarity_score


# --- 예시 ---
# image_path = "path/to/your/hanbok_image.jpg"
# image = Image.open(image_path)
# text = "아름다운 한복을 입은 여성"

# score_a = get_cosine_similarity_score(image, text)
# print(f"👉 Score A (의미 일치도): {score_a:.4f}")

### 3단계: Score B - 방법 1 (설명 풍부함) 점수 계산
# 가지고 있는 '검증된 데이터셋'을 기준으로, 입력된 텍스트가 얼마나 표현력이 좋은지 평가합니다.
# 3-1. 사전 준비: 데이터셋 벡터 DB 구축 (최초 1회만 실행)
# 가지고 있는 모든 이미지들을 벡터로 변환하여 유사도 검색을 위한 데이터베이스를 만듭니다.
# 이 부분은 실제 데이터셋 경로와 구조에 맞게 수정해야 합니다.
# 예시: dataset = [{'image_path': 'path1.jpg', 'caption': '캡션1'}, ...]
# all_image_embeddings = []
# for item in dataset:
#     image = Image.open(item['image_path'])
#     # processor와 clip_model을 사용해 이미지 벡터 추출
#     # all_image_embeddings.append(embedding)
# print("✅ 데이터셋 이미지 벡터 DB 구축 완료!")

# 3-2. 점수 계산 함수 구현
# 새로운 이미지가 들어왔을 때, DB에서 '쌍둥이 이미지'를 찾고 그 캡션들과 비교하여 점수를 냅니다.
# from sacrebleu.metrics import BLEU


def get_method1_score(input_image, input_text, image_db_embeddings, db_captions):
    """유사 이미지 캡션 그룹과 비교하여 BLEU 점수를 계산합니다."""
    # 1. 입력 이미지의 벡터 추출
    inputs = processor(images=input_image, return_tensors="pt").to(device)
    with torch.no_grad():
        input_embedding = clip_model.get_image_features(**inputs).cpu().numpy()

    # 2. DB에서 가장 유사한 Top 5 이미지 검색
    similarities = cosine_similarity(input_embedding, image_db_embeddings)
    top_k_indices = np.argsort(similarities[0])[-5:][::-1]  # 가장 유사한 5개의 인덱스

    # 3. Top 5 이미지의 캡션들을 '참조 캡션 그룹'으로 설정
    reference_captions = [db_captions[i] for i in top_k_indices]

    # 4. sacrebleu를 사용해 BLEU 점수 계산
    bleu = BLEU()
    # BLEU 점수는 0~100 스케일이므로 100으로 나눠 정규화
    score = bleu.corpus_score([input_text], [reference_captions]).score / 100.0

    return score, reference_captions


# --- 예시 ---
# score_b, refs = get_method1_score(image, text, all_image_embeddings, all_captions)
# print(f"👉 Score B (설명 풍부함): {score_b:.4f}")
# print(f"   (참조된 캡션: {refs})")

### 4단계: Score C - 방법 2 (사실 정확성) 점수 계산
# 이미지 속 핵심 객체들을 텍스트가 실제로 언급하는지 확인하여 점수를 매깁니다.
# 방법 2를 위한 모델 및 프로세서 로드 (OWL-ViT v2)
from transformers import Owlv2Processor, Owlv2ForObjectDetection

owl_processor = Owlv2Processor.from_pretrained("google/owlv2-base-patch16-ensemble")
owl_model = Owlv2ForObjectDetection.from_pretrained(
    "google/owlv2-base-patch16-ensemble"
).to(device)


def get_method2_score(image, text, keywords):
    """이미지에서 키워드를 탐지하고, 텍스트에 포함되었는지 확인합니다."""
    # 1. 이미지에서 키워드 목록 탐지
    texts = [keywords]
    inputs = owl_processor(text=texts, images=image, return_tensors="pt").to(device)
    with torch.no_grad():
        outputs = owl_model(**inputs)

    # 2. 탐지 결과 처리
    target_sizes = torch.Tensor([image.size[::-1]]).to(device)
    results = owl_processor.post_process_object_detection(
        outputs=outputs, target_sizes=target_sizes, threshold=0.2
    )

    detected_keywords = set()
    for i in range(len(results[0]["scores"])):
        box_text = keywords[results[0]["labels"][i]]
        detected_keywords.add(box_text)

    if not detected_keywords:
        return 0.0  # 이미지에서 아무 키워드도 탐지되지 않으면 0점

    # 3. 텍스트에 탐지된 키워드가 얼마나 포함되었는지 계산
    mentioned_count = 0
    for keyword in detected_keywords:
        if keyword in text:
            mentioned_count += 1

    score = mentioned_count / len(detected_keywords)
    return score, list(detected_keywords)


# --- 예시 ---
# keywords_building = ["기와", "단청", "처마", "기둥"]
# score_c, detected = get_method2_score(image, text, keywords_building)
# print(f"👉 Score C (사실 정확성): {score_c:.4f}")
# print(f"   (이미지에서 탐지된 키워드: {detected})")


### 5단계: 최종 점수 종합하기
# 세 가지 점수를 가중 평균하여 최종 점수를 산출합니다. 가중치는 프로젝트의 목적에 맞게 조절할 수 있습니다.
def get_final_score(
    score_a, score_b, score_c, weights={"a": 0.5, "b": 0.25, "c": 0.25}
):
    """세 가지 점수를 가중 평균하여 최종 점수를 계산합니다."""
    final_score = (
        (weights["a"] * score_a) + (weights["b"] * score_b) + (weights["c"] * score_c)
    )
    return final_score


# --- 종합 예시 ---
# final_score = get_final_score(score_a, score_b, score_c)
# print("\n--- 최종 결과 ---")
# print(f"의미 일치도 (A): {score_a:.4f}")
# print(f"설명 풍부함 (B): {score_b:.4f}")
# print(f"사실 정확성 (C): {score_c:.4f}")
# print(f"🏆 최종 종합 점수: {final_score:.4f}")
