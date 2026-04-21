# 智慧食堂（Smart Canteen）

基于计算机视觉与数据分析的智慧食堂原型系统。项目面向“菜品识别 + 剩菜率评估 + 经营分析”场景，提供实时视频识别、历史记录管理、统计看板与 AI 经营建议。

## 1. 项目目标

- 对餐盘图像进行自动识别，输出菜品类别与剩菜率。
- 记录识别历史，支持按时间与菜品维度统计分析。
- 通过可视化看板和 AI 对话提供经营优化建议。

## 2. 技术栈

### 后端

- `FastAPI`：REST API + WebSocket 服务
- `SQLAlchemy + SQLite`：数据持久化
- `OpenCV`：图像处理与几何变换
- `Ultralytics YOLOv8`：菜品目标检测
- `SAM (Segment Anything)`：分割与面积估计
- `Pandas + OpenPyXL`：Excel 报告导出

### 前端

- `React 19 + TypeScript + Vite`
- `Tailwind CSS v4`
- `Recharts`：趋势图与统计图
- `Framer Motion`：动画交互
- `Radix UI / Shadcn 风格组件`

## 3. 核心算法总结

项目采用“检测 + 分割 + 规则融合”的多阶段方案。

### 3.1 菜品检测（YOLOv8）

- 使用 `YOLOv8` 进行菜品与餐盘目标检测，识别类别包括米饭、馒头、各类菜品及餐盘。
- 支持按类别动态置信度阈值（如米饭、餐盘不同阈值）。
- 过滤异常大框，减少整盘误检造成的误报。

### 3.2 餐盘透视矫正与分格

- 先通过轮廓检测（Canny + 轮廓逼近）定位餐盘四角。
- 使用透视变换（`cv2.getPerspectiveTransform`）将餐盘对齐到标准模板尺寸。
- 按模板 ROI 分格（菜区、米饭区）进行后续面积计算。

### 3.3 剩菜面积估计（SAM + 特征判别）

- 在每个分格 ROI 上使用 SAM Box Prompt 进行候选分割。
- 对候选 Mask 进行食物/非食物判定，融合以下特征：
  - HSV 饱和度与亮度（抑制金属反光）
  - 纹理密度（Canny 边缘占比）
  - 拉普拉斯方差（颗粒感/锐度）
  - Sobel 梯度复杂度（区分平滑盘底与真实食物）
- 通过形态学开闭运算净化 Mask，计算格内剩余比例与全盘剩余率。

### 3.4 类别与分格空间匹配

- 将 YOLO 检测框与 SAM 分格中心距离匹配。
- 对米饭区执行更严格匹配约束，避免跨区误配。
- 输出结构化结果：`category`、`waste_rate`、`original_grid`。

### 3.5 可视化增强

- 生成剩菜结果图与复杂度热力图（Sobel 梯度 + 伪彩色叠加），辅助运维调参与复核。

## 4. 前后端设计

### 4.1 后端设计（`backend/`）

#### 模块划分

- `app.py`：API 入口、路由、启动/关闭生命周期
- `services/vision_service.py`：视觉推理核心（单例 + 后台线程）
- `services/ai_service.py`：经营问答（Qwen API）
- `services/config_service.py`：系统配置读写
- `services/report_service.py`：统计报表导出
- `models.py`：ORM 模型（`MealRecord`、`WasteDetail`）

#### 关键后端机制

- **实时处理链路**：后台线程持续采集摄像头帧并推理，前端拉取 MJPEG 视频流。
- **通信机制**：
  - HTTP：上传、抓拍、统计、历史、导出
  - WebSocket：`/ws/status` 推送实时检测数量
- **缓存策略**：对首页摘要、趋势、口味分析做 5 分钟内存缓存。
- **数据模型**：
  - `MealRecord`：总剩菜率、置信度、结果图路径、热力图路径
  - `WasteDetail`：单菜品剩余率与所属分格

### 4.2 前端设计（`frontend/`）

#### 页面结构

- 登录页（本地校验）
- 控制台总览（实时视频 + 核心指标）
- 统计分析页（菜品排行、搜索）
- 历史记录页（分页、删除、详情）
- AI 专家页（多轮对话 + Markdown 渲染）
- 系统设置页（识别参数、AI 参数、硬件参数、数据维护）

#### 前端交互设计特点

- 统一 `Dashboard` 作为状态与数据编排中心。
- 通过 WebSocket 获取实时检测计数，减少轮询成本。
- 自动模式下，当检测数达到阈值自动触发抓拍分析（含冷却时间）。
- 支持明暗主题切换、动画反馈、图表与骨架屏提升可用性。

## 5. 目录结构（核心）

```text
Smart_canteen/
├─ backend/                    # FastAPI 后端
│  ├─ app.py
│  ├─ models.py
│  ├─ database.py
│  └─ services/
├─ frontend/                   # React 前端
│  ├─ src/components/
│  └─ src/hooks/
├─ 剩菜面积计算/               # SAM 分割与面积计算模块
├─ 标准框多菜品识别/           # YOLO 数据合成、训练、验证脚本
├─ static/                     # 上传结果图/导出报告
├─ run_server.py
├─ start_all.bat
└─ requirements.txt
```

## 6. 主要接口概览

- 识别与采集：`/api/video_feed`、`/api/capture`、`/api/upload`
- 统计分析：`/api/dashboard/summary`、`/api/dashboard/trends`、`/api/stats/taste`
- 历史管理：`/api/records`、`/api/records/{id}/details`、`/api/records/{id}`
- AI 与配置：`/api/ai/chat`、`/api/config`
- 数据导出/清理：`/api/reports/export`、`/api/stats/clear`
- 实时推送：`/ws/status`

## 7. 快速开始

### 7.1 环境要求

- Python 3.9+
- Node.js 18+
- Windows（项目内路径与脚本主要按 Windows 配置）
- 摄像头设备（实时模式）

### 7.2 后端启动

```bash
pip install -r requirements.txt
python run_server.py
```

后端默认地址：`http://localhost:8000`（文档：`/docs`）

### 7.3 前端启动

```bash
cd frontend
npm install
npm run dev
```

前端默认地址：`http://localhost:5173`

也可使用根目录脚本一键启动：`start_all.bat`

### 7.4 配置项

- `.env`：数据库、摄像头、模型路径、识别阈值
- `config.json`：前端可调参数（识别、AI、系统）

> 注意：请先确认 `YOLO_MODEL_PATH` 指向本机实际模型文件。

### 7.5 Python 依赖说明（`requirements.txt`）

`requirements.txt` 已按项目代码中的实际导入同步整理，覆盖：

- 后端 API 与数据层：`fastapi`、`uvicorn`、`sqlalchemy`、`python-multipart`、`pydantic-settings`、`httpx`、`requests`
- 视觉识别与深度学习：`numpy`、`opencv-python`、`pillow`、`matplotlib`、`torch`、`torchvision`、`ultralytics`、`segment-anything`
- 统计导出：`pandas`、`openpyxl`
- 数据集与工具脚本：`pyyaml`、`tqdm`、`rembg`

## 8. 训练与算法开发相关脚本

- `标准框多菜品识别/synthesize_tray_strict.py`：合成训练数据（固定分格贴图生成 YOLO 标签）
- `标准框多菜品识别/train_model.py`：YOLOv8 训练
- `标准框多菜品识别/valid_model.py`：测试集评估（mAP/Precision/Recall）
- `剩菜面积计算/area_sam.py`：SAM 分割、食物判别、剩菜率计算主逻辑

## 9. 当前实现说明

- 系统已具备端到端闭环：实时识别 → 数据入库 → 可视化分析 → 报告导出 → AI 建议。
- 代码中存在部分“本地绝对路径”与“开发期默认配置”（如模型路径、登录账号），部署前建议统一改为环境变量或配置中心管理。
