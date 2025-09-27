# 🧠 Image-Caption Appropriateness Estimation using CLIP + Regressor

이 프로젝트는 이미지와 텍스트(캡션) 쌍의 적절성을 예측하는 인공지능 모델을 학습하는 실험입니다.  
OpenAI의 CLIP 모델을 활용해 이미지와 텍스트를 벡터화하고, 이를 입력으로 받아 **적절성 점수(0.0~1.0)**를 예측하는 회귀 모델을 학습합니다.

---

## 📁 프로젝트 폴더 구조

```
cd_practice/
├── code/
│   └── test.py            # 메인 실행 파일
├── src/
│   ├── data.csv           # 이미지-문장-점수 데이터셋
│   └── img/               # 이미지 파일들
│       ├── cat.jpg
│       ├── dog.jpg
│       ├── car.jpg
│       └── ...
```

---

## 💻 개발 환경

| 항목        | 내용                            |
|-------------|---------------------------------|
| OS          | Windows 10 64bit                |
| Python      | 3.12.x                          |
| GPU 사용    | Yes (CUDA 환경)                |
| 실행 방법   | 터미널 (Git Bash, CMD, VS Code) |
| CLIP 모델   | ViT-B/32                        |

---

## 📦 주요 라이브러리

아래는 필수 패키지 목록입니다:

```bash
pip install torch torchvision pandas pillow git+https://github.com/openai/CLIP.git
```

| 라이브러리  | 버전 (예시)       |
|-------------|-------------------|
| torch       | 2.2.1             |
| torchvision | 0.17.1            |
| pandas      | 2.2.1             |
| pillow      | 10.2.0            |
| clip        | 최신 GitHub 버전  |

---

## 🚀 실행 방법

1. 프로젝트 폴더 구조에 맞게 파일 배치
2. 이미지와 `data.csv`가 `src/` 폴더 안에 있는지 확인
3. 아래 명령어로 실행:

```bash
cd cd_practice
python code/test.py
```

4. 실행 결과 예시:

```text
[Epoch 0] 평균 Loss: 0.1603
...
🧪 예측된 적절성 점수: 0.6077
```

---

## 📊 데이터 설명 (`src/data.csv`)

CSV 구성:

| image_path | caption                                    | label |
|------------|--------------------------------------------|-------|
| cat.jpg    | "A Siamese cat with blue eyes..."          | 1.0   |
| cat.jpg    | "A dog is running in the yard."            | 0.0   |
| car.jpg    | "A Genesis Electrified G80..."             | 1.0   |
| ...        | ...                                        | ...   |

- `image_path`: 이미지 파일명 (src/img/ 폴더 안에 있어야 함)
- `caption`: 해당 이미지에 대한 문장
- `label`: 적절성 점수 (0.0~1.0)

---

## 🧠 모델 개요

- ✅ 입력: 이미지와 문장의 CLIP 벡터
- ✅ 출력: 적절성 점수 (0.0 ~ 1.0)
- ✅ 모델: 간단한 MLP 회귀 모델
- ✅ 손실 함수: MSELoss
- ✅ 평가 예시:

| 문장                                         | 실제 점수 | 예측 점수 |
|----------------------------------------------|-----------|------------|
| "A Siamese cat with blue eyes..."            | 0.9       | 0.98       |
| "A cat is sitting on a table outside."       | 0.5       | 0.60       |
| "A small dog is sitting on a chair indoors." | 0.2       | 0.37       |

---

## 💾 기타

- CLIP 모델은 실행 시 자동 다운로드됩니다.
- GPU가 있으면 학습 속도가 더 빠릅니다.
- reproducibility를 위해 random seed 고정도 고려할 수 있습니다.