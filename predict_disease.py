import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms, models
from PIL import Image
import numpy as np
import cv2
import sys
import os

class MobileNetGradCAM(nn.Module):
    def __init__(self):
        super(MobileNetGradCAM, self).__init__()
        self.mobilenet = models.mobilenet_v3_small()
        num_ftrs = self.mobilenet.classifier[3].in_features
        self.mobilenet.classifier[3] = nn.Linear(num_ftrs, 2)
        
        self.gradients = None
        self.activations = None

    def activations_hook(self, grad):
        self.gradients = grad

    def forward(self, x):
        x = self.mobilenet.features(x)
        
        if x.requires_grad:
            x.register_hook(self.activations_hook)
        self.activations = x
        
        x = self.mobilenet.avgpool(x)
        x = torch.flatten(x, 1)
        x = self.mobilenet.classifier(x)
        return x

    def get_activations_gradient(self):
        return self.gradients
    
    def get_activations(self, x):
        return self.activations

from detect_tumor import detect_and_localize_tumor, MobileNetGradCAM

def predict_and_locate(image_path):
    return detect_and_localize_tumor(image_path)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python predict_disease.py <path_to_image_or_url>")
        print("Example: python predict_disease.py data/brain_tumor/yes/Y1.jpg")
    else:
        predict_and_locate(sys.argv[1])

