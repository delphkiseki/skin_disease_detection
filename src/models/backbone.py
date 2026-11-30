import torch
from torch import nn
from torchvision import models


class SkinLesionClassifier(nn.Module):
    """Classificateur basé sur EfficientNet-B0 pré-entraîné."""

    def __init__(self, num_classes: int = 7, pretrained: bool = True):
        super().__init__()

        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        self.backbone = models.efficientnet_b0(weights=weights)

        in_features = self.backbone.classifier[1].in_features

        self.backbone.classifier[1] = nn.Linear(in_features, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)
