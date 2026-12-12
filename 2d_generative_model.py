import torch
import torch.nn as nn
import torch.optim as optim

class SimpleGenerator(nn.Module):
    """
    A simple 2D Generative model (DCGAN architecture based) for generating synthetic MRI slices.
    """
    def __init__(self, latent_dim=100, img_size=64):
        super(SimpleGenerator, self).__init__()
        self.latent_dim = latent_dim
        self.img_size = img_size
        
        self.init_size = img_size // 4
        self.l1 = nn.Sequential(nn.Linear(latent_dim, 128 * self.init_size ** 2))
        
        self.conv_blocks = nn.Sequential(
            nn.BatchNorm2d(128),
            nn.Upsample(scale_factor=2),
            nn.Conv2d(128, 128, 3, stride=1, padding=1),
            nn.BatchNorm2d(128, 0.8),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Upsample(scale_factor=2),
            nn.Conv2d(128, 64, 3, stride=1, padding=1),
            nn.BatchNorm2d(64, 0.8),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(64, 1, 3, stride=1, padding=1),
            nn.Tanh(),
        )

    def forward(self, z):
        out = self.l1(z)
        out = out.view(out.shape[0], 128, self.init_size, self.init_size)
        img = self.conv_blocks(out)
        return img

class SimpleDiscriminator(nn.Module):
    """
    A simple Discriminator for the 2D Generator.
    """
    def __init__(self, img_size=64):
        super(SimpleDiscriminator, self).__init__()
        self.model = nn.Sequential(
            nn.Conv2d(1, 16, 3, stride=2, padding=1),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Dropout2d(0.25),
            nn.Conv2d(16, 32, 3, stride=2, padding=1),
            nn.ZeroPad2d((0, 1, 0, 1)),
            nn.BatchNorm2d(32, 0.8),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Dropout2d(0.25),
            nn.Conv2d(32, 64, 3, stride=2, padding=1),
            nn.BatchNorm2d(64, 0.8),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Dropout2d(0.25),
        )
        # Determine output size
        ds_size = img_size // 2 ** 3
        self.adv_layer = nn.Sequential(nn.Linear(64 * ds_size ** 2, 1), nn.Sigmoid())

    def forward(self, img):
        out = self.model(img)
        out = out.view(out.shape[0], -1)
        validity = self.adv_layer(out)
        return validity

def test_2d_generative_model():
    print("Testing 2D Generative Model (Synthetic MRI Scans)...")
    
    latent_dim = 100
    generator = SimpleGenerator(latent_dim=latent_dim)
    discriminator = SimpleDiscriminator()
    
    # Generate dummy latent vector
    z = torch.randn(1, latent_dim)
    
    # Generate an image
    synthetic_img = generator(z)
    print(f"Generated Synthetic MRI slice shape: {synthetic_img.shape}")
    
    # Pass through discriminator
    validity = discriminator(synthetic_img)
    print(f"Discriminator output (validity): {validity.item():.4f}")
    
    print("Test passed!\n")

if __name__ == "__main__":
    test_2d_generative_model()
