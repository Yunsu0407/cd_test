import pandas as pd
import os
import torch
import torch.nn as nn
import torch.optim as optim
import clip
from PIL import Image

# 🔧 경로 설정
base_dir = os.path.dirname(os.path.abspath(__file__))  # code 폴더 위치
data_path = os.path.join(base_dir, "..", "src", "data.csv")
df = pd.read_csv(data_path)

# 🧠 CLIP 모델 로드
device = "cuda" if torch.cuda.is_available() else "cpu"
model_clip, preprocess = clip.load("ViT-B/32", device=device)


# 🧩 상태 벡터 생성 함수 (이미지 + 텍스트 임베딩)
def get_state(image_path, caption):
    image = preprocess(Image.open(image_path)).unsqueeze(0).to(device)
    text = clip.tokenize([caption]).to(device)
    with torch.no_grad():
        img_feat = model_clip.encode_image(image)
        txt_feat = model_clip.encode_text(text)
    return torch.cat([img_feat, txt_feat], dim=1)


# 🧠 회귀 모델 정의
class Regressor(nn.Module):
    def __init__(self):
        super(Regressor, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(512 + 512, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid(),  # 0.0 ~ 1.0 범위 제한
        )

    def forward(self, x):
        return self.net(x)


# 🧪 학습 데이터 준비
transitions = []
for i, row in df.iterrows():
    img_path = os.path.join(base_dir, "..", "src", "img", row["image_path"])
    state = get_state(img_path, row["caption"])
    label = float(row["label"])
    transitions.append((state, label))

# 🛠 모델 설정
regressor = Regressor().to(device)
optimizer = optim.Adam(regressor.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()

# 📈 학습 루프
for epoch in range(100):
    total_loss = 0.0
    for state, label in transitions:
        pred = regressor(state)
        target = torch.tensor([[label]], dtype=torch.float32).to(device)
        loss = loss_fn(pred, target)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total_loss += loss.item()

    if epoch % 10 == 0:
        avg_loss = total_loss / len(transitions)
        print(f"[Epoch {epoch}] 평균 Loss: {avg_loss:.4f}")

# 🔍 테스트
test_img_path = os.path.join(base_dir, "..", "src", "img", "cat.jpg")
# test_caption = "A Siamese cat with blue eyes is sitting on a wooden table outside." # 0.9
test_caption = "A cat is sitting on a table outside."  # 0.5
# test_caption = "A small dog is sitting on a chair indoors." # 0.2
test_state = get_state(test_img_path, test_caption)

with torch.no_grad():
    pred_score = regressor(test_state).item()
    print(f"\n🧪 예측된 적절성 점수: {pred_score:.4f}")
