import pandas as pd
import os
import torch
import torch.nn as nn
import torch.optim as optim
import clip
from PIL import Image

base_dir = os.path.dirname(os.path.abspath(__file__))  # code 폴더 경로
data_path = os.path.join(base_dir, "..", "src", "data.csv")
df = pd.read_csv(data_path)

# CLIP 모델 로드
device = "cuda" if torch.cuda.is_available() else "cpu"
model, preprocess = clip.load("ViT-B/32", device=device)


# 이미지 + 텍스트를 임베딩 → 상태 벡터
def get_state(image_path, caption):
    image = preprocess(Image.open(image_path)).unsqueeze(0).to(device)
    text = clip.tokenize([caption]).to(device)
    with torch.no_grad():
        img_feat = model.encode_image(image)
        txt_feat = model.encode_text(text)
    return torch.cat([img_feat, txt_feat], dim=1)


# Q-Network 정의
class QNet(nn.Module):
    def __init__(self):
        super(QNet, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(512 + 512, 256),
            nn.ReLU(),
            nn.Linear(256, 3),  # [나쁨, 중간, 좋음]
        )

    def forward(self, x):
        return self.net(x)


# 행동(action) 정의: label 값 → 정수로 변환
def label_to_action(label):
    if label >= 0.75:
        return 2  # 좋음
    elif label >= 0.25:
        return 1  # 중간
    else:
        return 0  # 나쁨


# 상태-행동-보상 데이터 만들기
transitions = []
for i, row in df.iterrows():
    img_path = os.path.join(base_dir, "..", "src", "img", row["image_path"])
    state = get_state(img_path, row["caption"])
    action = label_to_action(row["label"])
    reward = row["label"]
    transitions.append((state, action, reward))

# 모델 초기화
qnet = QNet().to(device)
optimizer = optim.Adam(qnet.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()

# 훈련
for epoch in range(100):
    for state, action, reward in transitions:
        q_vals = qnet(state)
        target = q_vals.clone().detach()
        target[0][action] = reward  # 정답 보상만 갱신
        loss = loss_fn(q_vals, target)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    if epoch % 10 == 0:
        print(f"[Epoch {epoch}] Loss: {loss.item():.4f}")

# 테스트
test_state = get_state(
    os.path.join(base_dir, "..", "src", "img", "cat.jpg"),
    "someone is running through the track",
)
with torch.no_grad():
    q = qnet(test_state)
    print("Q-values:", q)
    action = torch.argmax(q).item()
    print("예측된 평가:", ["나쁨", "중간", "좋음"][action])
