# Tech Lab 数据维护

- 项目：编辑 data/projects.json。每日任务自动发现尚未收录的公开、非 fork、非归档仓库，生成 data/repository-candidates.json；审核分类与简介后加入项目清单。
- 文章：仅将已经审核、允许公开的 Markdown 放入公开仓库 knowledge/articles/。保留 title、category、tags（JSON 数组）、date（YYYY-MM-DD）、status 字段；新增 publish: true 可自动进入网站索引。旧文章兼容 data/published-articles.json。注意：publish 不是访问控制，未审核资料须留在私有仓库或本地。
- ChatGPT、Claude、Obsidian：先在本地导出 Markdown、检查隐私、来源与技术准确性，再按上面的文章格式提交。没有配置跨平台自动读取权限，不会自动采集历史聊天。
- 专利：维护 data/patents.json，法律状态仅在核查后填写 legal_status、verified_at（YYYY-MM-DD）、status_source（HTTPS 原始证据链接）。不根据公开编号推断授权。不自动覆盖原始专利数据。
- 本地构建：python3 scripts/build_data.py
- 每日同步：GitHub Actions 的 Build public site data，UTC 00:15（北京时间 08:15），也支持手动触发。API 失败时任务失败并保留已提交的快照。
- 自动生成的 articles.json、index.json、stats.json、search.json、github-metrics.json、repository-candidates.json、feed.xml 不应手工维护。
- GitHub Pages：若使用 branch 发布，GITHUB_TOKEN 推送不保证触发 Pages 构建；需要确认实际发布记录，或在 Settings > Pages 配置专用 Actions 部署流程。

## 项目收录原则

John's Tech Lab 仅展示计算机、网络技术、网络安全、AI 技术、软件工程及相关技术工具和技术笔记。教育、考试、语言学习、诗文等应用不收录，即使使用计算机技术开发。自动发现的仓库仅作为候选，必须按此原则审核后加入正式清单。不得因移除展示而删除原仓库。
