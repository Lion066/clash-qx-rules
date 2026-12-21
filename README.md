# clash-qx-rules

将 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)（`meta` 分支 `geo/geosite/*.yaml`）每日自动转换为 Quantumult X `filter_remote` 可直接订阅的 `.list` 文件，供 Clash/Mihomo 与 Quantumult X 共用同一权威规则上游。

- **Clash / Mihomo 端**：直接引用 `MetaCubeX/meta-rules-dat` 官方 `.mrs` 文件（性能最佳）。
- **Quantumult X 端**：引用本仓库 `quantumultx/*.list`（不包含策略名，由 `force-policy` 控制）。
- **更新频率**：GitHub Actions 每日 08:15（UTC+8）自动构建，仅在规则内容实际变化时提交。
- 本仓库仅包含转换脚本与公开规则产物，不含任何个人域名、订阅链接或凭证。

## 规则列表

| 输出文件 (`quantumultx/`) | 上游 (`MetaCubeX/meta-rules-dat`) |
| :--- | :--- |
| `OpenAI.list` | `openai.yaml` |
| `Claude.list` | `anthropic.yaml` |
| `Copilot.list` | `github-copilot.yaml` |
| `Gemini.list` | `google-gemini.yaml` |
| `Perplexity.list` | `perplexity.yaml` |
| `MetaAI.list` | `meta-ai.yaml` |
| `PayPal.list` | `paypal.yaml` |
| `Notion.list` | `notion.yaml` |
| `Spotify.list` | `spotify.yaml` |
| `Facebook.list` | `facebook.yaml` |
| `Instagram.list` | `instagram.yaml` |
| `Threads.list` | `threads.yaml` |
| `TikTok.list` | `tiktok.yaml` |
| `Apple.list` | `apple.yaml` |
| `Amazon.list` | `amazon.yaml` |
| `Microsoft.list` | `microsoft.yaml` |
| `GlobalMedia.list` | `category-media.yaml` |
| `Global.list` | `geolocation-!cn.yaml` |
| `ChinaMax.list` | `cn.yaml` |
