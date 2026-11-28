# Lecture 11 Visual Asset Sources

All web diagrams and schematics for SE-801 Lecture 11 are stored in `web_assets/`.

## 1. Dive into Deep Learning (D2L) Textbook Figures

- **Source Repository:** [`d2l-ai/d2l-en`](https://github.com/d2l-ai/d2l-en)
- **License:** Apache License 2.0 (`Apache-2.0`)

| Local PNG | Local SVG | Source URL | D2L Chapter / Topic Reference |
| --- | --- | --- | --- |
| `functionclasses.png` | `functionclasses.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/functionclasses.svg | D2L Ch. 8 (Modern CNNs) — ResNet: Function Classes |
| `residual-block.png` | `residual-block.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/residual-block.svg | D2L Ch. 8 (Modern CNNs) — ResNet: Residual Block |
| `resnet-block.png` | `resnet-block.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/resnet-block.svg | D2L Ch. 8 (Modern CNNs) — ResNet: ResNet Block (with/without 1×1 conv) |
| `resnet18-90.png` | `resnet18-90.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/resnet18-90.svg | D2L Ch. 8 (Modern CNNs) — ResNet-18 Architecture |
| `conv-1x1.png` | `conv-1x1.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/conv-1x1.svg | D2L Ch. 7 (Convolutional Neural Networks) — Multiple Input and Output Channels (1×1 Convolution) |
| `conv1d.png` | `conv1d.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/conv1d.svg | D2L Ch. 15 (NLP Applications) — Sentiment Analysis CNN (1D Convolution) |
| `conv1d-channel.png` | `conv1d-channel.svg` | https://raw.githubusercontent.com/d2l-ai/d2l-en/master/img/conv1d-channel.svg | D2L Ch. 15 (NLP Applications) — Sentiment Analysis CNN (Multi-Channel 1D Convolution) |

## 2. Generated Schematic

- **Local PNG:** `bn_tensor_axes.png`
- **Reference:** Wu, Y., & He, K. (2018). *Group Normalization*. Proceedings of the European Conference on Computer Vision (ECCV 2018).
- **Description:** Publication-grade schematic comparing 4D `(N, C, H, W)` feature-map tensor normalization axes between BatchNorm (`nn.BatchNorm2d`, normalizing across `(N, H, W)` per channel `C`) and LayerNorm (`nn.LayerNorm`, normalizing across `(C, H, W)` per sample `N`), adapted conceptually from Wu & He (2018).
