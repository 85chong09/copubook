# Copubook - 智能字帖生成器

智能字帖生成器，支持汉字字帖生成，目前已实现汉字字帖生成功能，后续将支持数学、拼音等字帖类型。

## 功能特性

### 汉字字帖生成
- **多种生成模式**：
  - 按年级生成：支持人教版一到三年级所有生字
  - 随机生成：可指定从某个年级或全部年级中随机选取
  - 自定义输入：手动输入任意汉字生成字帖

- **丰富的样式配置**：
  - 格线样式：田字格、米字格、方格
  - 字体大小：60px - 150px 可调节
  - 间距调整：5px - 30px 可调节
  - 空心/实心字：支持描红模式
  - 拼音显示：可选择是否显示拼音
  - 页面布局：可自定义每页列数和行数

- **数据存储**：
  - 人教版一到三年级所有生字
  - 每个生字的笔画顺序
  - 每个生字的拼音信息

## 技术架构

### 后端
- **框架**: Flask (Python)
- **数据库**: SQLite + SQLAlchemy
- **跨域支持**: Flask-CORS

### 前端
- **框架**: Vue.js 3
- **构建工具**: Vite
- **HTTP 客户端**: Axios
- **样式**: 原生 CSS (清新风格)

## 项目结构

```
copubook/
├── backend/                    # 后端项目
│   ├── data/                  # 数据文件
│   │   ├── grade1_chars.json  # 一年级生字
│   │   ├── grade2_chars.json  # 二年级生字
│   │   ├── grade3_chars.json  # 三年级生字
│   │   ├── grades_data.json   # 年级数据
│   │   ├── pinyin_data.json   # 拼音数据
│   │   └── stroke_data.json   # 笔画数据
│   ├── routes/                # API路由
│   │   ├── __init__.py
│   │   ├── characters.py      # 汉字相关API
│   │   └── practice.py        # 字帖生成API
│   ├── app.py                  # Flask应用入口
│   ├── config.py               # 配置文件
│   ├── init_db.py              # 数据库初始化脚本
│   ├── models.py               # 数据库模型
│   ├── requirements.txt        # Python依赖
│   └── run.py                  # 启动脚本
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/               # API封装
│   │   │   └── index.js
│   │   ├── App.vue            # 主组件
│   │   ├── main.js            # 入口文件
│   │   └── style.css          # 全局样式
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── start-backend.bat           # Windows后端启动脚本
├── start-frontend.bat          # Windows前端启动脚本
└── README.md
```

## 安装与运行

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端启动

1. 进入后端目录并安装依赖：
```bash
cd backend
pip install -r requirements.txt
```

2. 初始化数据库：
```bash
python init_db.py
```

3. 启动后端服务：
```bash
python run.py
```
后端服务将在 http://localhost:5000 启动

### 前端启动

1. 进入前端目录并安装依赖：
```bash
cd frontend
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```
前端服务将在 http://localhost:3000 启动

### Windows 快速启动

双击以下批处理文件：
- `start-backend.bat` - 启动后端服务
- `start-frontend.bat` - 启动前端服务

## API 接口

### 年级相关
- `GET /api/grades` - 获取所有年级列表
- `GET /api/grades/<id>/characters` - 获取指定年级的生字列表

### 汉字相关
- `GET /api/characters/search?q=汉字` - 搜索单个汉字
- `GET /api/characters/random?count=10&grade_id=1` - 获取随机汉字
- `POST /api/characters/batch` - 批量获取汉字信息

### 字帖生成
- `POST /api/practice/generate` - 生成字帖数据
- `POST /api/practice/preview` - 生成字帖预览 SVG

## 数据库模型

### Character (汉字表)
- `id`: 主键
- `char`: 汉字字符
- `pinyin`: 拼音
- `stroke_count`: 笔画数

### Stroke (笔画表)
- `id`: 主键
- `character_id`: 关联汉字ID
- `stroke_order`: 笔画顺序
- `stroke_name`: 笔画名称

### Grade (年级表)
- `id`: 主键
- `name`: 年级名称
- `description`: 描述

### GradeCharacter (年级汉字关联表)
- 关联年级和汉字，记录生字在年级中的顺序

## 后续开发计划

1. **数学字帖生成**：
   - 加减乘除练习题
   - 数字描红
   - 竖式计算练习

2. **拼音字帖生成**：
   - 声母、韵母描红
   - 拼音组合练习
   - 拼音书写练习

3. **功能增强**：
   - 更多字体支持
   - 自定义水印
   - 批量导出 PDF
   - 用户收藏功能

## 许可证

MIT License
