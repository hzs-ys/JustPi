# JustPi

![Python](https://img.shields.io/badge/Python-3-blue?logo=python)
![Algorithm](https://img.shields.io/badge/Algorithm-Chudnovsky-orange)
![Engine](https://img.shields.io/badge/Engine-GMP-green)
![AI Generated](https://img.shields.io/badge/AI-Generated-blueviolet)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)

**Just π. Nothing else.**

一个基于 Chudnovsky 算法、增量二分拆分与 GMP
加速的持续高精度圆周率计算引擎。

A continuously expanding, high-precision π computation
engine powered by Chudnovsky, binary splitting and GMP.

## ✨ 项目特性

- **高精度计算**：采用 Chudnovsky 级数，每项约贡献 14.18 位十进制精度。
- **二分拆分**：通过递归合并大整数运算结果计算级数。
- **增量计算**：复用上一轮的 P、Q、T，只计算新增级数项。
- **GMP 加速**：优先使用 `gmpy2`，未安装时自动回退到 Python 原生大整数。
- **持续扩展**：默认从小数点后 10,000 位开始，每轮目标精度翻倍。
- **实时监控**：展示计算阶段、已完成位数、目标位数、速度、耗时和级数进度。
- **自动保存**：通过临时文件和 `os.replace()` 更新最新完整结果。
- **手动停止**：支持 Ctrl+C 停止计算，并处理 Python 抛出的 MemoryError。

## 🚀 快速开始

需要 Python 3.8 或更高版本（原生回退路径使用 `math.isqrt`）。建议使用支持 ANSI 转义序列的终端。

下载仓库后，在项目目录中运行：

```bash
python -m pip install -r requirements.txt
python pi_Gen1_with_gmpy2.py
```

也可以直接运行脚本，无须安装第三方库；此时将使用 Python 原生大整数。

## ⚙️ 参数配置

在 `pi_Gen1_with_gmpy2.py` 顶部修改以下参数：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `START_DIGITS` | `10000` | 初始小数位数 |
| `GROWTH` | `2` | 每轮目标位数的增长倍数，建议使用大于 1 的整数 |
| `GUARD_DIGITS` | `40` | 额外保护位数 |
| `REFRESH` | `0.25` | 终端刷新间隔（秒） |
| `AUTO_SAVE` | `True` | 是否自动保存结果 |
| `SAVE_FILE` | `"pi_result.txt"` | 结果文件路径 |

## 🧮 算法原理

Chudnovsky 公式：

$$
\frac{1}{\pi} =
\frac{12}{640320^{3/2}}
\sum_{k=0}^{\infty}
\frac{(-1)^k(6k)!(13591409+545140134k)}
{(3k)!(k!)^3 640320^{3k}}
$$

程序通过二分拆分计算整数三元组 `(P, Q, T)`，再使用高精度整数平方根和整数除法得到缩放后的 π。

每轮复用上一轮的级数结果，仅对新增区间执行二分拆分。整数平方根、最终除法和十进制格式化仍会在每轮重新执行。

默认目标精度变化：

```text
10,000 → 20,000 → 40,000 → 80,000 → 160,000 → ...
```

## 📊 终端监控

以下为界面字段示意，并非实际性能测试：

```text
========================================
        PI INFINITY ENGINE v1.0
========================================
Engine       : GMP / gmpy2
Algorithm    : Chudnovsky + BS
Status       : Computing series
----------------------------------------
Digits done  : ...
Next target  : ...
Speed        : ... digits/s
Average      : ... digits/s
Precision    : ...
Guard digits : 40
Runtime      : ...
Last round   : ... s
----------------------------------------
Series terms : ...
----------------------------------------
PI = 3.141592653589793...
----------------------------------------
Press Ctrl+C to stop.
```

级数进度条仅反映级数项的计算进度，并不代表平方根、除法、格式化和文件保存等全部阶段的进度。

## 💾 结果保存

默认在当前工作目录生成 `pi_result.txt`，内容为十进制圆周率文本：

```text
3.14159265358979323846264338327950288419716939937510...
```

上面的省略号仅用于展示，实际文件保存完整的本轮结果。每次保存会覆盖上一轮结果，而不是追加。

结果文件及临时文件默认由 `.gitignore` 排除。

## ⚠️ 注意事项

- 程序没有预设最大计算位数，实际精度受内存、CPU、磁盘和运行时间限制。
- 精度不断翻倍可能造成大量内存消耗，建议根据设备性能及时停止。
- 自动保存的是计算结果文本，而非可恢复的计算状态；重启程序会从初始精度重新计算。
- 保护位用于降低截断误差风险；当前版本未实现独立的逐位正确性验证。
- Python 3.11+ 环境下，脚本会解除整数转字符串的默认位数限制，以支持高精度输出。
- 计算速度取决于硬件、Python 版本和所用大整数引擎；目前未提供经实测验证的性能基准。

## 📁 项目结构

```text
.
├── pi_Gen1_with_gmpy2.py
├── README.md
├── .gitignore
└── requirements.txt
```

## 🤝 贡献

欢迎通过 Issues 和 Pull Requests 提出算法优化、性能改进和功能建议。

## 📄 License

本项目采用 MIT License 开源许可证。

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

---

**Developed with ChatGPT · Directed by Human**
*Exploring π, one digit at a time.*
