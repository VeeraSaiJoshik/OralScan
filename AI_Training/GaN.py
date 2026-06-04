import os
import random
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from torchvision.utils import save_image
from PIL import Image

LESION_DIR     = "./data/lesions"
CAVITY_DIR     = "./data/cavities"
FACE_DIR       = "./data/faces"
OUTPUT_DIR     = "./gan_outputs"
IMG_SIZE       = 256
BATCH_SIZE     = 8
CHANNELS       = 3
COND_CHANNELS  = 6
EPOCHS         = 200
LR             = 2e-4
BETA1          = 0.5
LAMBDA_L1      = 100.0
DEVICE         = torch.device("cuda" if torch.cuda.is_available() else "cpu")

os.makedirs(OUTPUT_DIR, exist_ok=True)


class LesionToFaceDataset(Dataset):
    def __init__(self, lesion_dir, cavity_dir, face_dir, img_size=IMG_SIZE):
        self.lesions  = sorted([p for p in Path(lesion_dir).rglob("*")
                                if p.suffix.lower() in {".png", ".jpg", ".jpeg"}])
        self.cavities = sorted([p for p in Path(cavity_dir).rglob("*")
                                if p.suffix.lower() in {".png", ".jpg", ".jpeg"}])
        self.faces    = sorted([p for p in Path(face_dir).rglob("*")
                                if p.suffix.lower() in {".png", ".jpg", ".jpeg"}])
        if not (len(self.lesions) == len(self.cavities) == len(self.faces)):
            raise RuntimeError("lesion / cavity / face counts must match")

        self.img_size = img_size
        self.base = transforms.Compose([
            transforms.Resize((img_size, img_size)),
        ])

    def build_aug(self):
        return transforms.Compose([
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(
                brightness=random.uniform(0.1, 0.3),
                contrast=random.uniform(0.1, 0.3),
                saturation=random.uniform(0.1, 0.3),
                hue=random.uniform(0.0, 0.05),
            ),
            transforms.ToTensor(),
            transforms.Normalize([0.5] * CHANNELS, [0.5] * CHANNELS),
        ])

    def __len__(self):
        return len(self.lesions)

    def __getitem__(self, idx):
        lesion = self.base(Image.open(self.lesions[idx]).convert("RGB"))
        cavity = self.base(Image.open(self.cavities[idx]).convert("RGB"))
        face   = self.base(Image.open(self.faces[idx]).convert("RGB"))

        aug = self.build_aug()
        seed = random.randint(0, 2**31 - 1)

        torch.manual_seed(seed); random.seed(seed)
        lesion = aug(lesion)
        torch.manual_seed(seed); random.seed(seed)
        cavity = aug(cavity)
        torch.manual_seed(seed); random.seed(seed)
        face = aug(face)

        cond = torch.cat([lesion, cavity], dim=0)
        return cond, face


class UNetDown(nn.Module):
    def __init__(self, in_c, out_c, norm=True):
        super().__init__()
        layers = [nn.Conv2d(in_c, out_c, 4, 2, 1, bias=False)]
        if norm:
            layers.append(nn.BatchNorm2d(out_c))
        layers.append(nn.LeakyReLU(0.2, inplace=True))
        self.block = nn.Sequential(*layers)

    def forward(self, x):
        return self.block(x)


class UNetUp(nn.Module):
    def __init__(self, in_c, out_c, dropout=0.0):
        super().__init__()
        layers = [
            nn.ConvTranspose2d(in_c, out_c, 4, 2, 1, bias=False),
            nn.BatchNorm2d(out_c),
            nn.ReLU(inplace=True),
        ]
        if dropout > 0:
            layers.append(nn.Dropout(dropout))
        self.block = nn.Sequential(*layers)

    def forward(self, x, skip):
        x = self.block(x)
        return torch.cat([x, skip], dim=1)


class Generator(nn.Module):
    def __init__(self, in_c=COND_CHANNELS, out_c=CHANNELS, f=64):
        super().__init__()
        self.d1 = UNetDown(in_c, f, norm=False)
        self.d2 = UNetDown(f, f * 2)
        self.d3 = UNetDown(f * 2, f * 4)
        self.d4 = UNetDown(f * 4, f * 8)
        self.d5 = UNetDown(f * 8, f * 8)
        self.d6 = UNetDown(f * 8, f * 8)
        self.d7 = UNetDown(f * 8, f * 8)
        self.d8 = UNetDown(f * 8, f * 8, norm=False)

        self.u1 = UNetUp(f * 8, f * 8, dropout=0.5)
        self.u2 = UNetUp(f * 16, f * 8, dropout=0.5)
        self.u3 = UNetUp(f * 16, f * 8, dropout=0.5)
        self.u4 = UNetUp(f * 16, f * 8)
        self.u5 = UNetUp(f * 16, f * 4)
        self.u6 = UNetUp(f * 8, f * 2)
        self.u7 = UNetUp(f * 4, f)

        self.final = nn.Sequential(
            nn.ConvTranspose2d(f * 2, out_c, 4, 2, 1),
            nn.Tanh(),
        )

    def forward(self, x):
        d1 = self.d1(x); d2 = self.d2(d1); d3 = self.d3(d2); d4 = self.d4(d3)
        d5 = self.d5(d4); d6 = self.d6(d5); d7 = self.d7(d6); d8 = self.d8(d7)
        u1 = self.u1(d8, d7)
        u2 = self.u2(u1, d6)
        u3 = self.u3(u2, d5)
        u4 = self.u4(u3, d4)
        u5 = self.u5(u4, d3)
        u6 = self.u6(u5, d2)
        u7 = self.u7(u6, d1)
        return self.final(u7)


class Discriminator(nn.Module):
    def __init__(self, in_c=COND_CHANNELS + CHANNELS, f=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_c, f, 4, 2, 1),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(f, f * 2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(f * 2), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(f * 2, f * 4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(f * 4), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(f * 4, f * 8, 4, 1, 1, bias=False),
            nn.BatchNorm2d(f * 8), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(f * 8, 1, 4, 1, 1),
        )

    def forward(self, cond, target):
        return self.net(torch.cat([cond, target], dim=1))


def weights_init(m):
    name = m.__class__.__name__
    if "Conv" in name:
        nn.init.normal_(m.weight.data, 0.0, 0.02)
    elif "BatchNorm" in name:
        nn.init.normal_(m.weight.data, 1.0, 0.02)
        nn.init.constant_(m.bias.data, 0)


def train():
    dataset = LesionToFaceDataset(LESION_DIR, CAVITY_DIR, FACE_DIR, IMG_SIZE)
    loader  = DataLoader(dataset, batch_size=BATCH_SIZE,
                         shuffle=True, num_workers=2, drop_last=True)

    G = Generator().to(DEVICE).apply(weights_init)
    D = Discriminator().to(DEVICE).apply(weights_init)

    bce = nn.BCEWithLogitsLoss()
    l1  = nn.L1Loss()
    optG = optim.Adam(G.parameters(), lr=LR, betas=(BETA1, 0.999))
    optD = optim.Adam(D.parameters(), lr=LR, betas=(BETA1, 0.999))

    fixed_cond, fixed_face = next(iter(loader))
    fixed_cond = fixed_cond.to(DEVICE)

    for epoch in range(1, EPOCHS + 1):
        for cond, real in loader:
            cond, real = cond.to(DEVICE), real.to(DEVICE)

            optD.zero_grad()
            fake = G(cond)
            d_real = D(cond, real)
            d_fake = D(cond, fake.detach())
            loss_d = (bce(d_real, torch.ones_like(d_real)) +
                      bce(d_fake, torch.zeros_like(d_fake))) * 0.5
            loss_d.backward()
            optD.step()

            optG.zero_grad()
            d_fake_for_g = D(cond, fake)
            loss_g_gan = bce(d_fake_for_g, torch.ones_like(d_fake_for_g))
            loss_g_l1  = l1(fake, real) * LAMBDA_L1
            loss_g = loss_g_gan + loss_g_l1
            loss_g.backward()
            optG.step()

        print(f"[epoch {epoch:03d}/{EPOCHS}] "
              f"D={loss_d.item():.3f} G_gan={loss_g_gan.item():.3f} "
              f"G_l1={loss_g_l1.item():.3f}")

        if epoch % 10 == 0 or epoch == 1:
            with torch.no_grad():
                samples = G(fixed_cond).detach().cpu()
            save_image(samples, f"{OUTPUT_DIR}/epoch_{epoch:03d}.png",
                       normalize=True, nrow=4)
            torch.save(G.state_dict(), f"{OUTPUT_DIR}/G_epoch_{epoch:03d}.pt")


if __name__ == "__main__":
    train()
