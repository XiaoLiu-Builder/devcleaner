# devcleaner

**看清 C 盘被什么占用，并安全地回收空间 —— 为 Windows 开发者而生。**



![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)



![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)



![Platform](https://img.shields.io/badge/Platform-Windows-0078D6.svg)



![Status](https://img.shields.io/badge/status-MVP-orange.svg)

[English](./README.md) · [简体中文](./README.zh-CN.md)

## 为什么做这个

作为开发者，C 盘很快就被塞满，但通用清理工具并不懂你的环境：它们漏掉

`node_modules`、npm/pip/conda 缓存、下载的模型权重、WSL/Hyper-V 虚拟磁盘和 Docker 数据，

还让你靠猜判断什么能删。

**devcleaner** 扫描 Windows 开发者真正会堆积的东西，按清晰的三级安全模型归类，

在删除任何东西之前先给你一份预览方案（dry-run）。

## 效果预览



```
$ devcleaner scan

Total on disk: 256.0 MB
  safe     : 256.0 MB
  review   : 0 B
  protected: 0 B

Docker (inspect manually):
Docker CLI not found (skipped).

Size      Risk  Category     Title         Path
--------  ----  -----------  ------------  -----------------------------------------
236.7 MB  safe  System temp  User TEMP     C:\Users\Administrator\AppData\Local\Temp
 19.3 MB  safe  System temp  Windows Temp  C:\Windows\Temp
```



* **开发者视角**—— 包缓存、项目依赖、模型权重、虚拟磁盘、Docker。

* **三级安全模型**——`safe` 可自动清理，`review` 需人工确认，`protected` 永不自动删除。

* **默认 dry-run**—— 先预览方案；只有显式加 `--apply` 才会真正删除。

* **零硬依赖**—— 基于 Python 标准库，几秒装好。

* **报告导出**—— 支持 Markdown / JSON，方便存档或接入 CI。

## 快速开始

> 需要 Windows 上的 Python 3.11+。

### 源码安装



```
git clone https://github.com/XiaoLiu-Builder/devcleaner.git
cd devcleaner
pip install -e .
```

### 免安装直接运行



```
set PYTHONPATH=src
python -m devcleaner scan
```

## 命令一览



| 命令                                                  | 作用                                    |
| --------------------------------------------------- | ------------------------------------- |
| `devcleaner scan`                                   | 扫描缓存，按占用大小排序输出表格。                     |
| `devcleaner scan --json`                            | 以 JSON 输出扫描结果。                        |
| `devcleaner report --format md --out report.md`     | 导出 Markdown 报告。                       |
| `devcleaner report --format json --out report.json` | 导出 JSON 报告。                           |
| `devcleaner clean`                                  | **Dry-run**：展示可回收空间，不删除任何内容。          |
| `devcleaner clean --apply`                          | 真正清理 `safe` 级别条目。                     |
| `devcleaner clean --include-review --apply`         | 同时清理 `review` 级别条目（如 `node_modules`）。 |

## 安全模型



| 级别          | 含义          | 是否自动清理                | 示例                                                   |
| ----------- | ----------- | --------------------- | ---------------------------------------------------- |
| `safe`      | 可再生的缓存      | 加 `--apply` 后清理       | npm/pip/conda/pnpm/yarn 缓存、临时目录                      |
| `review`    | 可重装的依赖      | 需加 `--include-review` | `node_modules`、`__pycache__`                         |
| `protected` | 权重 / 磁盘 / 卷 | **永不**自动删除            | Hugging Face、Ollama 权重，WSL/Hyper-V `.vhdx`，Docker 数据 |

> 模型权重和虚拟磁盘会列出占用大小供你查看，但 devcleaner 
>
> **绝不会**
>
> 自行删除它们。

## 扫描范围



* **包缓存**——npm、pip、conda、Yarn、pnpm

* **项目依赖**——`node_modules`、`__pycache__`

* **模型权重**——Hugging Face、Ollama、Torch Hub

* **虚拟磁盘**——WSL / Hyper-V `.vhdx` / `.vhd`（仅报告）

* **系统临时**—— 用户 TEMP、Windows Temp

* **Docker**——`docker system df` 摘要，供人工查看

## 路线图



* [ ] 可选 `rich` 依赖，输出彩色表格

* [ ] 更多缓存：Gradle/Maven、Go 构建缓存、Cargo 仓库、VS Code / Electron 缓存

* [ ] 交互式磁盘占用树状视图

* [ ] 配置文件支持包含 / 排除规则

* [ ] 系统托盘一键清理 / 定时清理

* [ ] 可选图形界面

## 贡献

欢迎 Issue 和 PR。可先从上面的路线图里挑一项；较大的改动建议先开 Issue 讨论。

请保持 "标准库优先" 原则：引入新的硬依赖需要充分理由。

## 许可证

[MIT](./LICENSE)