# Repository Guidelines
## 项目结构与模块组织
- `main.py`: 轻量示例脚本，调用 `google.genai` 执行内容生成；将来可在此拆分为 `src/` 与 `tests/`。
- 资料文件：若干中文说明 `.txt` 与规则 `.xlsx`，视为需求与知识库输入；放置于仓库根目录，使用时请保持文件名与编码不变。
## 构建、测试与本地运行
- 创建环境：`python -m venv .venv && .\\.venv\\Scripts\\activate`。
- 安装依赖：`pip install google-genai`（需要访问 PyPI；无法联网时请使用离线包）。
- 运行示例：`python main.py`，会调用 Gemini 生成简短说明。
- 建议命令别名：将来新增包后可添加 `pip install -r requirements.txt` 与 `python -m pytest`。
## 编码风格与命名约定
- Python 3.10+，四空格缩进，UTF-8 编码；遵循 PEP 8，函数/变量使用 `snake_case`，常量 `UPPER_SNAKE_CASE`。
- 网络与凭证：不要在代码中硬编码 API Key；请通过环境变量 `GOOGLE_API_KEY` 注入，并可使用 `.env`（需在 `.gitignore` 中忽略）。
- 依赖分层：将外部调用封装为独立模块，方便替换与测试；保持注释简洁，仅针对非直观逻辑。
## 测试指南
- 当前无测试；新增功能时请在 `tests/` 下使用 `pytest`，文件命名 `test_*.py`，测试函数命名 `test_*`。
- 优先覆盖：API 调用参数校验、错误处理、关键路径分支；如依赖网络，使用 mock 或录制数据。
- 覆盖率建议 ≥80%，引入 `coverage.py` 时将配置放入 `pyproject.toml`。
## 提交与 Pull Request
- 目前无历史约定，推荐使用 Conventional Commits，如 `feat: add prompt builder`、`fix: guard missing api key`。
- 提交前请运行本地测试/静态检查并清理敏感信息；PR 描述需包含变更摘要、动机、验证方式（命令输出或截图）及相关任务链接。
- 小步提交，保持单一主题；变更涉及外部接口时在描述中注明兼容性与回滚方案。
## 安全与配置提示
- 凭证管理：使用环境变量或密钥管理服务；避免将 Key 写入代码或版本控制。
- 网络受限环境下，准备离线依赖包并在 PR 中说明；必要时提供可重复的本地验证步骤。
- 数据文件含业务规则，修改前请先备份并记录来源；确保遵守保密要求。
