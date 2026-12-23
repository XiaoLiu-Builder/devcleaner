# 发布与增长清单（GitHub 爆火准备）

> 项目已具备可运行 MVP。这份清单用来把它从"能跑"推到"有人 star、有人转发"。

## 一、发布前必做（门槛项）

- [ ] **README 命令全部实跑一遍**：安装、`scan`、`report`、`clean` 复制即可用，无报错。
- [ ] 把真实终端截图 / 录屏（GIF）放到 README 首屏；表格或动图比纯文字转化率高。
- [ ] 仓库描述（About）写一句话定位：`Safely reclaim Windows developer cache space — npm/pip/conda/node_modules/weights/disks.`
- [ ] 添加 Topics：`windows` `disk-cleanup` `developer-tools` `cli` `python` `cache` `devops`。
- [ ] 确认 LICENSE 为 MIT/Apache，协议badge 可点。
- [ ] 提交示例报告 `examples/sample-report.md`，让访客一眼看到输出长什么样。
- [ ] 打第一个 tag：`git tag -a v0.1.0 -m "MVP"` 并发布 Release，附 changelog。
- [ ] 加 Issue 模板（bug / 功能建议），降低反馈门槛。

## 二、首屏钩子（决定停留与 star）

爆款 README 首屏顺序：**一句话定位 → 真实演示 → 安装命令 → 安全模型**。
- 痛点要具体："C 盘被 `node_modules` 和模型权重塞满，通用工具看不懂开发者环境"。
- 差异化要一眼可见：三级安全模型、默认 dry-run、零硬依赖、报告导出。
- 命令必须"真"：README 里每条命令在干净环境跑通过，路径和注释核对无误。

## 三、推广渠道与节奏

| 渠道 | 发什么 | 注意点 |
|---|---|---|
| GitHub Trending | 靠 star 增速自然上榜，先积累首批 star | 发布后 24–72 小时是关键窗口 |
| Hacker News (Show HN) | 英文项目故事 + 演示截图 | 标题写清"做了什么、解决什么痛点"，别堆形容词 |
| Reddit | r/python、r/selfhosted、r/windows | 贴工具实测，回帖积极答疑 |
| V2EX / 掘金 / 思否 | 中文实测文章 + 命令截图 | 讲清"我自己 C 盘满了才做这个"的真实背景 |
| 小红书 / 推特/X | 终端动图 + 前后对比释放空间 | 中文社区对"C 盘清理"共鸣强 |
| Product Hunt | 上线日置顶 | 准备好一句话演示和截图 |
| Awesome 列表 | 提交到 awesome-python、awesome-windows 等 | 被收录带来长尾流量 |

## 四、持续涨星要素

- **路线图公开**：README 的 Roadmap 让贡献者知道能帮什么，Issue 认领制。
- **Changelog**：每个 Release 写清新增/修复，老用户有回访理由。
- **可扩展**：把扫描项做成易注册的结构，欢迎别人加新缓存（Gradle/Maven/Go/Cargo…）。
- **回应快**：发布初期集中回 Issue 和评论，热度窗口内的互动会推高排名。
- **真实可信**：不夸大功能；标 MVP 的地方就标 MVP，避免被喷"标题党"。

## 五、可快速补的加分项

- [ ] 彩色表格（可选 `rich`）
- [ ] 配置文件：包含 / 排除规则、目录白名单
- [ ] 更多包管理器缓存识别
- [ ] 磁盘占用树状可视化
- [ ] 一键定时清理 / 系统托盘

## 六、风险提醒

- 清理类工具**信任成本高**：默认 dry-run、永不自动删权重和磁盘，是立身之本，不要为了"强力"删掉保护逻辑。
- 只在用户明确选择的条目上删除；误删依赖可重装，误删权重/磁盘代价大，保护线不能松。
