import torch
import timm
import os
from torchvision import datasets, transforms
from torch import nn, optim
from torch.utils.data import DataLoader

# Device
device = "cuda" if torch.cuda.is_available() else "cpu"

# Dataset Path
data_dir = "data"

# Transforms
transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.RandomHorizontalFlip(),
    transforms.ToTensor()
])

# Load Dataset
train_data = datasets.ImageFolder(os.path.join(data_dir, "train"), transform=transform)
val_data = datasets.ImageFolder(os.path.join(data_dir, "test"), transform=transform)

train_loader = DataLoader(train_data, batch_size=16, shuffle=True)
val_loader = DataLoader(val_data, batch_size=16)

# Model (🔥 EfficientNet)
model = timm.create_model("efficientnet_b4", pretrained=True, num_classes=2)
model.to(device)

# Loss + Optimizer
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.0001)

# Training
for epoch in range(5):
    model.train()
    total_loss = 0

    for images, labels in train_loader:
        images, labels = images.to(device), labels.to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    print(f"Epoch {epoch+1}, Loss: {total_loss}")

# Save Model
torch.save(model.state_dict(), "deepfake_model.pth")
print("Model saved!")