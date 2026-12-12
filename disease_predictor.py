import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
import matplotlib.pyplot as plt

class SimpleCNN(nn.Module):
    def __init__(self):
        super(SimpleCNN, self).__init__()
        self.conv1 = nn.Conv2d(1, 16, 3, padding=1)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(32 * 56 * 56, 128)
        self.fc2 = nn.Linear(128, 2)
        
        # Placeholder for gradients in Grad-CAM
        self.gradients = None

    def activations_hook(self, grad):
        self.gradients = grad

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        
        # Hook for Grad-CAM on last conv layer
        if x.requires_grad:
            x.register_hook(self.activations_hook)
            
        self.features = x
        
        x = x.view(-1, 32 * 56 * 56)
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return x

    def get_activations_gradient(self):
        return self.gradients
    
    def get_activations(self, x):
        return self.features

def generate_gradcam(model, image_tensor, target_class=None):
    """
    Generates Grad-CAM heatmap for a given model and image.
    """
    model.eval()
    
    output = model(image_tensor)
    if target_class is None:
        target_class = output.argmax(dim=1).item()
        
    model.zero_grad()
    output[0, target_class].backward(retain_graph=True)
    
    gradients = model.get_activations_gradient()
    pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])
    
    activations = model.get_activations(image_tensor).detach()
    
    for i in range(activations.size(1)):
        activations[:, i, :, :] *= pooled_gradients[i]
        
    heatmap = torch.mean(activations, dim=1).squeeze()
    heatmap = F.relu(heatmap)
    heatmap /= torch.max(heatmap)
    
    return heatmap.numpy()

def test_disease_predictor():
    print("Testing Disease Predictor (Brain Tumor)...")
    model = SimpleCNN()
    
    # Dummy input representing a 224x224 grayscale MRI scan
    dummy_mri = torch.randn(1, 1, 224, 224, requires_grad=True)
    
    # Run model
    output = model(dummy_mri)
    prediction = "Tumor" if output.argmax(dim=1).item() == 1 else "Normal"
    print(f"Prediction: {prediction}")
    
    # Generate Grad-CAM (localization)
    heatmap = generate_gradcam(model, dummy_mri)
    print(f"Grad-CAM generated. Heatmap shape: {heatmap.shape}")
    print("Test passed!\n")

if __name__ == "__main__":
    test_disease_predictor()
