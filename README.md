# SmartDesk

Windows 桌面图标自动整理工具。使用 LLM 对桌面文件进行语义分类，自动移动到分类子文件夹，并按区域编排图标位置。

## 功能

- 扫描用户桌面顶层文件与文件夹
- LLM 语义分类到固定四类：**工具 / 游戏 / 文件 / 其他**（OpenAI 兼容 API）
- 自动收纳到 `Desktop/SmartDesk/<类别>/`，保持桌面简洁
- 按 YAML 配置的区域编排图标位置
- 撤销最近一次整理
- 每周日 22:00 自动整理（任务计划 / 常驻进程）
- 每次整理输出 JSON 报告

详细需求见 [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)。

## 快速开始（开发中）

```bash
# 安装依赖
pip install -e .

# 复制配置
copy .env.example .env
copy config\config.example.yaml config\config.yaml

# 编辑 .env 填入 API_KEY、BASE_URL、MODEL

# 立即整理
smartdesk organize

# 查看状态
smartdesk status

# 撤销上次整理
smartdesk undo

# 注册 Windows 任务计划
smartdesk install-task
```

## 配置

- `.env`：API 密钥与模型（`API_KEY`、`BASE_URL`、`MODEL`）
- `config/config.yaml`：区域映射、调度时间、桌面路径等

环境要求：**Python 3.10+**。LLM 默认每批处理 50 个文件。图标布局按单屏网格，不区分主/副显示器。

## 许可证

MIT
