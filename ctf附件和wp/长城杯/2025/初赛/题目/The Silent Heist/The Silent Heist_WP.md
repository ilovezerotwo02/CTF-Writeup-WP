---
赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）
年份: 2025
阶段: 初赛（2025-12-28 线上）
题目: The Silent Heist
方向: AI安全
来源: blog.moling.ink（墨凌） https://blog.moling.ink/articles/2025-ccb-ciscn/；sunnyhmz.top（VMw@r3） https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup；aristore.top https://aristore.top/posts/CISCN2025Quals/；蚁景网安实验室 https://www.yijinglab.com/specialized/20260116083502
抓取时间: 2026-12-13
完整度: 完整
---

# The Silent Heist AI安全 Writeup

## 题面

> 目标银行部署了一套基于 Isolation Forest (孤立森林) 的反欺诈系统。该系统不依赖传统的黑名单，而是通过机器学习严密监控交易的 20 个统计学维度。系统学习了正常用户的行为模式（包括资金流向、设备指纹的协方差关系等），一旦发现提交的数据分布偏离了“正常模型”，就会立即触发警报。
> 我们成功截取了一份包含 1000 条正常交易记录的流量日志 (public_ledger.csv)。请你利用统计学方法分析这份数据，逆向推导其多维特征分布规律，并伪造一批新的交易记录。

## 公开题解

### 来源：blog.moling.ink（墨凌）

> 原文：https://blog.moling.ink/articles/2025-ccb-ciscn/

### The Silent Heist

 ```python import pandas as pd import numpy as np import socket import time  def solve():     df = pd.read_csv('misc\public_ledger.csv')     df.columns = [f'feat_{i}' for i in range(20)]     means = df.mean()     cov_matrix = df.cov()      shrink_factor = 0.2     num_to_generate = 7000          samples = np.random.multivariate_normal(means, cov_matrix * shrink_factor, num_to_generate)      dist = np.linalg.norm(samples - means.values, axis=1)     safe_indices = np.argsort(dist)[:6200]     final_samples = samples[safe_indices]          fake_df = pd.DataFrame(final_samples, columns=df.columns)     fake_df[fake_df < 0] = 0      payload = fake_df.to_csv(index=False) + "\nEOF\n"      host = "39.105.197.135"     port = 22541          try:         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:             s.settimeout(60)             print(f"连接 {host}:{port}...")             s.connect((host, port))                          time.sleep(1)             try:                 print(s.recv(1024).decode(errors='ignore'))             except:                 pass             s.sendall(payload.encode())                          response = ""             while True:                 chunk = s.recv(4096).decode(errors='ignore')                 if not chunk: break                 response += chunk                 print(chunk, end="", flush=True)                 if "flag{" in response.lower():                     print("\n获取 Flag")                     break                 if "ALARM" in response:                     print("\n错误")                     break     except Exception as e:         print(f"\n[!] 连接异常: {e}")  if __name__ == "__main__":     solve() ``` |

[← Next 使用Docker从源码编译安装OpenClaw并配置Github Skill](https://blog.moling.ink/articles/configure-openclaw-with-docker-and-github/)

[2025 第一届 "经院杯" 网络安全竞赛 WP Prev →](https://blog.moling.ink/articles/2025-1st-zjtie-netsec/)

∧

### 来源：sunnyhmz.top（VMw@r3）

> 原文：https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup

## The Silent Heist

### 目标

- 利用已有 1000 条正常交易数据（`public_ledger.csv`）训练一个模型或统计分布；
- 生成一批新的交易记录（伪造数据）；
- 保证这些伪造数据：

  - 总金额 > $2,000,000；
  - 被 Isolation Forest 判定为“正常”；
  - 不重复原始数据；
  - 不能是直接复制粘贴原始数据。

### 加载数据

```python
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings("ignore")

# 假设你已经将 public_ledger.csv 加载到 df 中
df = pd.read_csv("public_ledger.csv")
```

### 构造 Isolation Forest 模型

```python
# 使用所有特征进行建模
features = [col for col in df.columns if col.startswith('f')]
X = df[features]

# 标准化（Isolation Forest 对尺度敏感）
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 构建 Isolation Forest 模型
iso_forest = IsolationForest(contamination=0.1, random_state=42)
iso_forest.fit(X_scaled)
```

### 获取原始数据的异常分数（验证模型）

```python
scores = iso_forest.decision_function(X_scaled)
df['anomaly_score'] = scores

# 查看前几条是否为正常
print(df.head())
```

### 使用`Gaussian Mixture Model (GMM)`来建模分布伪造数据生成策略

```python
from sklearn.mixture import GaussianMixture

# 训练 GMM 模型
gmm = GaussianMixture(n_components=5, random_state=42)
gmm.fit(X_scaled)

# 生成新样本
new_samples_scaled = gmm.sample(n_samples=1000)[0]

# 反标准化回原始空间
new_samples = scaler.inverse_transform(new_samples_scaled)
```

### 生成伪造数据

```python
# 假设你已生成 new_samples（形状为 (1000, 20)）
new_df = pd.DataFrame(new_samples, columns=features)

# 设置 feat_0（交易金额）为一个合理的分布（比如正态分布）
mean_amount = df['f0'].mean()
std_amount = df['f0'].std()

new_df['f0'] = np.random.normal(mean_amount, std_amount, 1000)
new_df['f0'] = np.abs(new_df['f0'])  # 保证非负

# 保证总金额 > 2,000,000
total_amount = new_df['f0'].sum()
if total_amount < 2000000:
    # 调整 feat_0 的值
    scale_factor = 2000000 / total_amount
    new_df['f0'] *= scale_factor
```

### 检查是否通过模型判断为“正常”

```python
# 重新标准化
new_samples_scaled = scaler.transform(new_df[features])

# 判断是否为正常
scores = iso_forest.decision_function(new_samples_scaled)
normal_count = (scores > 0).sum()
print(f"伪造数据中被判定为正常的数量：{normal_count} / 1000")
```

### 输出 CSV 格式

```python
# 转换为 CSV 字符串
csv_output = new_df.to_csv(index=False)

# 附加 EOF
final_output = csv_output + "\nEOF"

# 输出
print(final_output)
```

![长城杯初赛 Write Up图6.png](https://sunnyhmz.top/upload/%E9%95%BF%E5%9F%8E%E6%9D%AF%E5%88%9D%E8%B5%9B%20Write%20Up%E5%9B%BE6.png)

FLAG：flag{0e5f4496-ac33-4793-8d53-0f0c45f1283a}

### 来源：aristore.top

> 原文：https://aristore.top/posts/CISCN2025Quals/

## The Silent Heist

### Challenge

> 目标银行部署了一套基于 Isolation Forest (孤立森林) 的反欺诈系统。该系统不依赖传统的黑名单，而是通过机器学习严密监控交易的 20 个统计学维度。系统学习了正常用户的行为模式（包括资金流向、设备指纹的协方差关系等），一旦发现提交的数据分布偏离了“正常模型”，就会立即触发警报。
>
> 我们成功截取了一份包含 1000 条正常交易记录的流量日志 (public\_ledger.csv)。请你利用统计学方法分析这份数据，逆向推导其多维特征分布规律，并伪造一批新的交易记录。

### Solution

孤立森林是一种非参数化的异常检测算法，其核心思想是异常点往往稀少且不同。异常点远离高密度区域，在树中很快就会被孤立，路径长度较短；正常点处于高密度聚集区，要经过多次切分才能被孤立，路径长度较长。

先分析 `public_ledger.csv` 的统计特性：

python

```
1import pandas as pd2df = pd.read_csv('public_ledger.csv')3print(df.describe())4print(df.corr())
```

输出结果如下：

yaml

```
1                f0           f1           f2           f3  ...          f16          f17          f18          f192count  1000.000000  1000.000000  1000.000000  1000.000000  ...  1000.000000  1000.000000  1000.000000  1000.0000003mean    353.366066    27.518295    93.723774    82.976145  ...    31.057835    43.039691    14.267126    29.5046234std      25.761303     2.727274     2.828509     2.690375  ...     2.574662     2.468624     2.808017     2.1371935min     277.528901    19.139613    85.223702    75.070764  ...    22.914408    35.168580     5.381082    23.436739625%     335.406619    25.651252    91.867704    81.171030  ...    29.230476    41.424166    12.347197    28.079182750%     353.419892    27.557481    93.661490    82.935950  ...    31.025311    42.978489    14.239108    29.508814875%     370.928230    29.404009    95.605310    84.894005  ...    32.874875    44.669082    16.365519    31.0468819max     431.299163    35.577185   102.853029    90.399800  ...    39.317027    50.426151    23.295685    36.21432810 11[8 rows x 20 columns]12           f0        f1        f2        f3        f4  ...       f15       f16       f17       f18       f1913f0   1.000000  0.750063  0.716637  0.759383  0.507360  ...  0.821064  0.703803  0.702949  0.830558  0.79462014f1   0.750063  1.000000  0.806308  0.704578  0.689826  ...  0.749549  0.736088  0.696779  0.779997  0.58174715f2   0.716637  0.806308  1.000000  0.671494  0.614247  ...  0.694812  0.716734  0.773410  0.682263  0.66223816f3   0.759383  0.704578  0.671494  1.000000  0.725941  ...  0.890735  0.673606  0.728218  0.788946  0.69214817f4   0.507360  0.689826  0.614247  0.725941  1.000000  ...  0.697393  0.680010  0.491486  0.552296  0.47789518f5   0.662030  0.734213  0.810812  0.710760  0.553893  ...  0.629712  0.773858  0.697300  0.762147  0.68518019f6   0.787701  0.730347  0.764020  0.718250  0.612411  ...  0.674097  0.678779  0.801436  0.745377  0.70801720f7   0.700495  0.724452  0.671756  0.661123  0.674914  ...  0.759921  0.719829  0.561439  0.846569  0.58205021f8   0.636828  0.728840  0.795659  0.786771  0.796218  ...  0.723262  0.765611  0.835049  0.709286  0.58092622f9   0.843381  0.785895  0.708344  0.725701  0.620199  ...  0.778569  0.858284  0.718543  0.907205  0.71741623f10  0.757026  0.763784  0.726032  0.851975  0.699480  ...  0.744315  0.746124  0.805886  0.761826  0.71843524f11  0.705224  0.778396  0.779770  0.789787  0.668275  ...  0.747641  0.800492  0.839851  0.810376  0.69168625f12  0.702653  0.767262  0.802256  0.782943  0.838507  ...  0.739345  0.755160  0.740916  0.690307  0.63536926f13  0.789366  0.837702  0.832103  0.729791  0.587619  ...  0.831766  0.740468  0.800123  0.813361  0.70977827f14  0.682876  0.760312  0.798318  0.660775  0.647816  ...  0.796049  0.692311  0.592889  0.618375  0.68228428f15  0.821064  0.749549  0.694812  0.890735  0.697393  ...  1.000000  0.708625  0.680482  0.817315  0.72473329f16  0.703803  0.736088  0.716734  0.673606  0.680010  ...  0.708625  1.000000  0.711181  0.745379  0.68966530f17  0.702949  0.696779  0.773410  0.728218  0.491486  ...  0.680482  0.711181  1.000000  0.773676  0.60170431f18  0.830558  0.779997  0.682263  0.788946  0.552296  ...  0.817315  0.745379  0.773676  1.000000  0.70380332f19  0.794620  0.581747  0.662238  0.692148  0.477895  ...  0.724733  0.689665  0.601704  0.703803  1.00000033 34[20 rows x 20 columns]
```

可以发现 feat\_0 的均值在 350 左右，要达到 200 万就要生成大约 6000 条记录。通过相关系数矩阵发现 feat\_1 到 feat\_19 之间并非完全独立，比如说某些设备指纹特征之间存在强耦合，如果生成的特征破坏了这种协方差关系孤立森林会就会识别出异常。

由于已知数据是正常行为，我们可以假定这些数据服从多元正态分布，其概率密度函数由均值向量  和协方差矩阵  决定：

即使是符合正态分布的数据，落在 3 之外的点依然会被孤立森林认为足够稀少从而判定为异常。因此我们的解题策略是协方差收缩，引入一个收缩因子  ()，将生成的协方差矩阵设为 ，这会使得生成的点在保持特征间相关性的同时在空间上极度向均值中心  收缩。这样生成的数据都位于模型认为正常的区域，这些点的路径长度会达到最大值从而避开警报。

python

```
1import pandas as pd2import numpy as np3from pwn import *4 5df = pd.read_csv('public_ledger.csv')6context.log_level = 'debug'7# io = remote('IP', PORT)8 9# 统计学建模10mu = df.mean().values11sigma = df.cov().values12 13# 收缩因子14shrinkage_factor = 0.115# 样本总量16num_samples = 7000 17 18fake_data = np.random.multivariate_normal(mu, sigma * shrinkage_factor, num_samples)19 20gen_df = pd.DataFrame(fake_data, columns=[f'feat_{i}' for i in range(20)])21 22total_amount = gen_df['feat_0'].sum()23print(f"预估总金额 ${total_amount:.2f}")24 25io.recvuntil(b"Waiting for CSV Data Stream (End with 'EOF')...")26io.send(gen_df.to_csv(index=False).encode('utf-8'))27io.send(b"\nEOF\n")28io.interactive()
```

得到返回：

text

```
1[--- SECURE BANKING GATEWAY v4.0 ---]2Task: Transfer > $2,000,000.003Security: IsolationForest (Strict Mode)4Constraints:51. No Transaction can be classified as Anomaly (-1).62. No Replay Attacks (Public data is blacklisted).73. No Duplicate Transactions.8-------------------------------------9Waiting for CSV Data Stream (End with 'EOF')...10[-] Analyzing Statistical Distribution...11Report: Value=$2,474,525.36 | Anomalies=0/700012[SUCCESS] Transaction Authorized.13Flag: "flag{79081194-427f-4d3b-ae5d-7dce04fe5a90}"
```

### FLAG

flag

```
🚩flag{79081194-427f-4d3b-ae5d-7dce04fe5a90}
```

### 来源：蚁景网安实验室

> 原文：https://www.yijinglab.com/specialized/20260116083502

## 1.1The Silent Heist

```
题目内容：目标银行部署了一套基于 Isolation Forest (孤立森林) 的反欺诈系统。该系统不依赖传统的黑名单，而是通过机器学习严密监控交易的 20 个统计学维度。系统学习了正常用户的行为模式（包括资金流向、设备指纹的协方差关系等），一旦发现提交的数据分布偏离了“正常模型”，就会立即触发警报。我们成功截取了一份包含 1000 条正常交易记录的流量日志 (public_ledger.csv)。请你利用统计学方法分析这份数据，逆向推导其多维特征分布规律，并伪造一批新的交易记录
```

那基本上就能看出本题模拟了一个典型的**对抗性机器学习**场景。目标是骗过一个已经上线的异常检测系统

目标系统是基于孤立森林的实时风控引擎，输入数据是20 维浮点数特征

金额目标：

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/2a4117ca-9254-4023-a1c9-d2127fe64219.png)

孤立森林不同于传统的分类算法（如 SVM 或神经网络），它属于**无监督学习**

核心逻辑就是算法随机选择特征并随机选择切分点，构建二叉树

且异常点往往具有“少”且“异”的特点，在空间中，它们远离高密度区域

路径长度异常点和正常点也是不一样的，

- **异常点**：只需要很少次数的随机切分就能被孤立出来，也就是处于树的浅层，路径短
- **正常点**：位于数据簇的中心，需要密集的切分才能被隔绝，也就是说处于树的深层，路径长
- **判定公式**：模型通过样本在多棵树中的平均路径长度计算异常评分。**路径越长，评分越低，数据越正常**

既然孤立森林难以孤立处于数据中心的点，那么我们的策略就是：**制造大量极其平庸的数据**

比如说，我们通过对截获的 1000 条日志进行统计：

计算每一列的平均值，计算每一列的标准差

只要生成的数据点无限趋近于各维度的均值 ，它们就会落在孤立森林最难切分的深处，逃过检测

由题目给的附件已知 feat\_0的均值 μ0≈353

那么计算所需条数：2,000,000/353≈5,6662,000,000/353≈5,666条

也就是说，我们只要生成 6,000 条数据。这不仅能稳过 2M 金额线，还能通过大量的微小数据分摊风险，避免单笔大额交易触发阈值告警

但是如果 6000 条数据完全一样，会被去重算法拦截

所以应该在均值 μ的基础上，注入一个尺度极小的**高斯白噪声**

**公式**：

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/e26cd51b-c395-4701-9b06-52676538b688.png)

这里 ϵ（扰动系数）设为 0.01左右，这保证了：

1. 每行数据在二进制层面都是唯一的
2. 在统计学层面，数据分布依然极度向中心靠拢

所以exp.py

```
import socketimport numpy as npimport pandas as pdimport io​# 1. 题目提供的部分日志数据（基于你提供的片段进行统计建模）# 在实际环境中，如果能下载完整csv，分析结果会更精确。def generate_payload():    # 统计特征 (均值 mu 和 标准差 sigma)    # 基于样本计算的近似值    means = np.array([        353.45, 27.56, 93.67, 82.78, 45.12, 4.23, 13.45, 51.67, 11.23, 30.56,         39.12, 84.78, 10.34, 82.12, 73.67, 18.89, 30.56, 41.89, 13.12, 27.56    ])    stds = np.array([        25.0, 2.5, 3.0, 3.0, 2.0, 2.5, 2.5, 2.0, 2.5, 3.0,        3.0, 3.0, 2.5, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 2.5    ])​    # 设定生成 6000 条记录以确保总金额 > 2,000,000    num_samples = 6000        print(f"[*] 正在生成 {num_samples} 条伪造交易记录...")        # 生成数据：均值 + 极小的随机扰动 (0.01倍标准差)    # 这样可以确保数据唯一（躲避去重检测）且极度接近中心（躲避异常检测）    generated_data = []    for _ in range(num_samples):        noise = np.random.normal(0, 0.01, size=20) * stds        row = means + noise        generated_data.append(row)        # 转换为 CSV 格式    df = pd.DataFrame(generated_data)    df.columns = [f'feat_{i}' for i in range(20)]        csv_buffer = io.StringIO()    df.to_csv(csv_buffer, index=False, float_format='%.6f')        payload = csv_buffer.getvalue()    return payload​def pwn_bank():    host = '182.92.11.65'    port = 30799        payload = generate_payload()        try:        # 2. 建立连接        print(f"[*] 正在连接到 {host}:{port}...")        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)        s.connect((host, port))                # 接收服务器欢迎语        # s.recv(1024)                 # 3. 发送数据        print("[*] 正在传输数据流并注入金额...")        s.sendall(payload.encode())                # 4. 发送结束标志        s.sendall(b"EOF\n")                # 5. 接收返回结果（Flag通常在这里）        print("[*] 等待银行系统响应...")        response = b""        while True:            data = s.recv(4096)            if not data:                break            response += data            # 如果收到 flag 格式，提前停止打印（假设格式为 flag{...}）            if b"flag" in response.lower():                break                        print("\n[+] 服务器响应结果:")        print(response.decode(errors='ignore'))                s.close()    except Exception as e:        print(f"[-] 错误: {e}")​if __name__ == "__main__":    pwn_bank()
```

![image](https://www.yijinglab.com/guide-img/d9634e2f-3b66-42e7-8279-c0877cdd70e5/e88eeed0-1aa5-473e-9e1b-932ad485dbc0.png)

