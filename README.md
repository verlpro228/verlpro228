<div align="center">

# Velpro

**Frontend Engineer · Full-Stack Developer · AI Builder**

把界面、系统与模型，做成一个完整可用的产品

[![Blog](https://img.shields.io/badge/Blog-velpro.xyz-0f172a?style=for-the-badge)](https://velpro.xyz)
[![Projects](https://img.shields.io/badge/Projects-%E6%B5%8F%E8%A7%88%E9%A1%B9%E7%9B%AE%E9%A1%B5-4F46E5?style=for-the-badge)](https://www.velpro.xyz/projects)
[![GitHub](https://img.shields.io/badge/GitHub-verlpro228-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/verlpro228)

</div>

---

## 关于我

前端开发工程师，习惯把一件事从头做到尾：

**写交互 → 写接口 → 设计数据 → 接入大模型 → 部署上线。**

- **前端**：Vue 3 / TypeScript 复杂交互与动效，ECharts 可视化大屏，UniApp 多端（H5 / 小程序 / App）
- **后端**：FastAPI 异步接口、JWT 鉴权、SSE 流式推送、WebSocket 实时通信
- **AI 应用**：RAG 知识库、Milvus 混合检索、BGE 重排序、LangGraph 工作流编排、多轮流式问答
- **工程**：Docker + Nginx 云端部署，单仓同域，前后端一体交付

> 阅读 · 检索 · 对话 —— 我为自己造了一座知识库，也把同一套工程方法放进了每个项目。

---

## 精选项目

### Velpro Blog · 全栈自研的 AI 技术博客

[![Online](https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF-velpro.xyz-0f766e?style=flat-square)](https://velpro.xyz)
[![Repo](https://img.shields.io/badge/%E6%BA%90%E7%A0%81-velpro--blog-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/verlpro228/velpro-blog)

从页面交互到接口设计，从数据持久化到部署上线，全部独立完成。

- **全栈架构**：Vue 3 + TypeScript + Vite + Pinia + Tailwind CSS · FastAPI + SQLAlchemy + MySQL
- **内容引擎**：内置 Markdown 编辑器与后台 CMS，文章、项目与个人资料可在线增删改查，改完即生效
- **全文检索**：Fuse.js 覆盖标题、标签与正文，配合输入防抖
- **AI 助手**：SSE 流式返回，支持多轮追问与随时终止，密钥仅保存在服务端
- **阅读体验**：GSAP + ScrollTrigger 动效、目录导航、阅读进度跟随、GitHub Discussions 评论
- **带走内容**：每篇文档一键导出 Markdown / PDF / JSON
- **部署**：Docker + Nginx，前后端同域单仓交付

### 实验室仪器知识服务平台 · AI 知识库

> 实习期间开发的 AI 知识服务平台

将设备手册、操作说明与培训文档转化为可检索、可交互的知识内容，支撑仪器识别、操作查询、设备问答与连续追问。

- **全链路闭环**：资料导入 → 解析入库 → 设备识别 → 知识检索 → 流式问答
- **RAG 编排**：LangGraph 工作流 + Milvus 混合检索 + BGE-M3 向量 + BGE Reranker 重排序
- **交互体验**：SSE 多轮流式问答、图文回答、会话历史恢复
- **技术栈**：Vue 3 · TypeScript · Vite · FastAPI · LangGraph · Milvus · MongoDB · MinIO

### 实验室信息化综合管理平台 · 大型全栈系统

面向科研院所、高校及医院的信息化管理平台，覆盖 15+ 核心业务模块。

- **实时交互**：WebSocket 实时数据交互
- **数据可视**：ECharts 可视化大屏
- **权限体系**：菜单、Tab 与按钮级动态权限
- **技术栈**：Vue 3 · TypeScript · Element Plus · Pinia · ECharts · WebSocket · FastAPI · MySQL

### CVita · 纯前端在线简历平台

[![Repo](https://img.shields.io/badge/%E6%BA%90%E7%A0%81-CVita--Resume-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/verlpro228/CVita-Resume)

零后端依赖的在线简历工具，支持简历编辑、实时预览、模板切换、PDF 导出与 JSON 备份。

- 6 套模板一键切换
- GSAP 3 动效 · html2canvas + jsPDF 导出
- 技术栈：Vue 3 · Vite 8 · Vue Router 4 · Element Plus · Tailwind CSS

### 实验室信息化系统 · UniApp 多端

一套代码同时发布 H5、微信小程序与 Android App，覆盖实验管理、培训考试、现场作业与费用管理。

- 在线考试全流程闭环
- 移动端 ECharts 图表优化
- 技术栈：UniApp · Vue 3 · TypeScript · Vite · Alova.js · Pinia · UnoCSS

### 其他作品

- [Velpro_Shopkeeper_Brain](https://github.com/verlpro228/Velpro_Shopkeeper_Brain) — 面向店主的 RAG 商品知识库问答（Python）：上传商品说明书 PDF/MD 入库，检索后由大模型回答
- [CVita 心理健康助手](https://www.velpro.xyz/projects) — SSE 流式对话、情绪识别与风险分级、知识库 CMS 与数据分析后台
- [DeskCaddy](https://github.com/verlpro228/DeskCaddy) — 屏幕底部的快捷方式托盘（C#），把桌面图标收纳进托盘
- [CXGC-Laboratory](https://github.com/verlpro228/CXGC-Laboratory) — 招新 H5 与后台管理

---

## 技术栈

| 领域 | 技术 |
|---|---|
| 前端 | Vue 3 · React · TypeScript · Vite · Pinia · Element Plus · Tailwind CSS · GSAP · Three.js · ECharts · UniApp |
| 后端 | Python · FastAPI · SQLAlchemy · Pydantic · SSE · WebSocket · JWT |
| 数据 | MySQL · PostgreSQL · MongoDB · Milvus · MinIO |
| AI | LangGraph · BGE-M3 · BGE Reranker · 混合检索 · RAG |
| 工程 | Docker · Nginx · Git |

---
<div align="center">

![GitHub Stats](https://github-readme-stats.vercel.app/api?username=verlpro228&show_icons=true&theme=tokyonight&hide_border=true&rank_icon=github) ![Top Langs](https://github-readme-stats.vercel.app/api/top-langs/?username=verlpro228&layout=compact&theme=tokyonight&hide_border=true)

</div>

## 联系我

- Blog：<https://velpro.xyz>
- Projects：<https://www.velpro.xyz/projects>
- GitHub：[@verlpro228](https://github.com/verlpro228)
