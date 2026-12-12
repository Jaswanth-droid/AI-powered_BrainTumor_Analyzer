import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms, models
from torch.amp import GradScaler, autocast
import numpy as np
import os

def build_model(device):
    # MobileNetV3 is specifically designed to run extremely fast on slow CPUs
    model = models.mobilenet_v3_small(weights='DEFAULT')
    
    # Freeze the base layers to drastically speed up CPU training
    for param in model.features.parameters():
        param.requires_grad = False
        
    # Replace the final layer to match your 2 classes: Normal vs Tumor
    num_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(num_features, 2)
    
    return model.to(device)

def run_phase(loader, model, criterion, device, optimizer=None, scaler=None):
    is_train = optimizer is not None
    model.train() if is_train else model.eval()
    
    running_loss, correct, total = 0.0, 0, 0
    
    with torch.set_grad_enabled(is_train):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            
            device_type = 'cuda' if torch.cuda.is_available() else 'cpu'
            with autocast(device_type=device_type):
                outputs = model(images)
                loss = criterion(outputs, labels)
            
            if is_train:
                optimizer.zero_grad()
                if scaler:
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    optimizer.step()
            
            running_loss += loss.item() * images.size(0)
            correct += (outputs.argmax(1) == labels).sum().item()
            total += labels.size(0)
            
    return running_loss / total, 100 * correct / total

def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using GPU: {device}")
    
    DATA_PATH = "data/brain_tumor"
    if not os.path.exists(DATA_PATH):
        print(f"Error: {DATA_PATH} not found.")
        return

    # Use high resolution 224x224 to improve feature detection
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    train_set_full = datasets.ImageFolder(root=DATA_PATH, transform=train_transform)
    val_set_full = datasets.ImageFolder(root=DATA_PATH, transform=val_transform)
    
    indices = np.arange(len(train_set_full))
    np.random.seed(42)
    np.random.shuffle(indices)
    split = int(0.8 * len(indices))
    
    train_data = Subset(train_set_full, indices[:split])
    val_data = Subset(val_set_full, indices[split:])

    train_loader = DataLoader(train_data, batch_size=32, shuffle=True, num_workers=0, pin_memory=True)
    val_loader = DataLoader(val_data, batch_size=32, shuffle=False, num_workers=0, pin_memory=True)

    model = build_model(device)
    
    criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
    optimizer = optim.AdamW(model.parameters(), lr=0.001)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, 'min', patience=2)
    scaler = GradScaler('cuda') if torch.cuda.is_available() else None

    # Increase epochs to 10 for higher accuracy
    epochs = 10
    print(f"Starting Lightning Fast Training for {epochs} Epochs...")
    for epoch in range(epochs):
        t_loss, t_acc = run_phase(train_loader, model, criterion, device, optimizer, scaler)
        v_loss, v_acc = run_phase(val_loader, model, criterion, device)
        
        scheduler.step(v_loss)
        print(f"Epoch {epoch+1}: Train Acc {t_acc:.2f}% | Val Acc {v_acc:.2f}% | Val Loss {v_loss:.4f}")

    os.makedirs('saved_models', exist_ok=True)
    model.to('cpu')
    torch.save(model.state_dict(), 'saved_models/brain_tumor_best.pth')
    print("Training complete! Model saved to saved_models/brain_tumor_best.pth")

if __name__ == "__main__":
    train()
