# Market scripts

- `validate.mjs`：校验 stable catalog 的必填字段、HTTPS artifact 地址和 SHA-256 格式。
- `validate-office.mjs`：校验 Office Suite 的 Agent/Skill 数量、贡献 ID、资源文件、默认 Skill、Agent 提示词引用与权限，以及状态工具报告的能力数量。
- `index-local.mjs --check`：检查本地插件索引是否与当前 Manifest 一致；不带 `--check` 时生成索引。
- `build_plugin.py`：构建插件归档；正式构建前确认目标版本 artifact 尚不存在，避免覆盖不可变发布物。

完整 Manifest schema 校验、真实消费者集成覆盖、本地安装 fixture 和发布流程自动化仍待补充；当前脚本不能替代这些验收。
