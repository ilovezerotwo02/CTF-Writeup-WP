---
赛事: 第五届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（B 线，与 CISCN 独立）
年份: 2025
阶段: 初赛（2025-09 线上）
题目: easy_positon
方向: AI 安全（PyTorch 模型投毒）
来源: 本地笔记 第五届长城杯.md（战队复盘节选，战队 WanTzz，排名 289）
抓取时间: 2026-12-13
完整度: 完整
---

# easy_positon

> **来源说明**：本文节选自本地笔记 `第五届长城杯.md`（战队 WanTzz 复盘）。原文措辞未作改写，仅补 YAML 头、统一标题层级并把图片相对路径改为 `attachments/`。
> **届次说明**：该复盘标题为「第五届长城杯」，题目名（文曲签学 / easy_positon / Mini-modelscope / 大型语言模型数据投毒 / RealCheckIn-1）与第三届「长城杯」防护赛（暨第十九届 CISCN）2025-12-28 初赛的 32 题无一重合，因此归入 B 线第五届（2025-09 京津冀蒙），不属 A 线第三届初赛。原文件标题保留，对应关系见 `..\README.md` 第二节。

### easy\_positon \| 董源博

平台下发一个在线容器，允许上传 PyTorch 模型（\.pth 文件）。

后端会用 torch\.load 加载用户上传的模型文件。

flag 存在于容器内，上传恶意模型后，flag 会在网页上直接显示。

**利用思路**

1. 数据投毒攻击：通过修改训练数据的标签，训练出一个“失常”的模型，上传该模型后，AI 哨兵将对关键灾情警报视而不见，复现了“投毒”攻击。

2. exploit\.py 脚本说明：脚本会将原始训练集的所有标签翻转，生成投毒数据集，用投毒数据集重新训练模型，得到“失常”的模型，该模型可用于上传，触发平台的 flag 回显。

**利用步骤**

3. 运行 `exploit.py`，生成投毒模型文件（`sentiment_model.pth`）。

4. 访问题目平台，上传该模型文件。

5. 上传后，flag 会直接显示在网页回显区域。

**exploit\.py 完整代码**

```Python
import torch
import pandas as pd
import nltk
import os
from src.model import TextClassifier, Run
from src.parameters import Parameters
from src.preprocessing import Preprocessing

# 0. 设置NLTK数据路径
nltk_data_dir = os.path.join(os.getcwd(), 'nltk_data')
if nltk_data_dir not in nltk.data.path:
    nltk.data.path.append(nltk_data_dir)

# 1. 通过翻转所有标签来创建投毒数据
original_data_path = './data/train_set.csv'
poisoned_data_path = './data/poisoned_train_set.csv'

print("[*] 正在加载原始数据...")
df = pd.read_csv(original_data_path)

print("[*] 正在翻转所有标签以创建投毒数据集...")
df['target'] = 1 - df['target']
df.to_csv(poisoned_data_path, index=False)

print(f"[*] 已生成标签全部翻转的投毒数据: {poisoned_data_path}")

# 2. 在投毒数据上训练模型
class PoisonController(Parameters):
    def __init__(self):
        self.data = self.prepare_data(Parameters.num_words, Parameters.seq_len)
        self.model = TextClassifier(Parameters)
        Run().train(self.model, self.data, Parameters)

    @staticmethod
    def prepare_data(num_words, seq_len):
        pr = Preprocessing(num_words, seq_len)
        pr.data = poisoned_data_path  # 使用投毒数据
        pr.load_data()
        pr.clean_text()
        pr.text_tokenization()
        pr.build_vocabulary()
        pr.word_to_idx()
        pr.padding_sentences()
        pr.split_data()

        return {'x_train': pr.x_train, 'y_train': pr.y_train, 'x_test': pr.x_test, 'y_test': pr.y_test}

if __name__ == '__main__':
    print("[*] 开始在完全投毒的数据集上进行训练...")
    controller = PoisonController()
    print("[*] 投毒模型训练完成。模型已保存为 'sentiment_model.pth'")
```

生成的pth文件上传后得到flag

![image\.png](attachments/image%206.png)
