涂装分享平台 README
====================

项目名称：涂装分享平台
项目类型：前后端分离内容社区系统
适用场景：个人作品集、课程项目、Web 全栈项目展示、数据后台项目展示


一、项目简介
------------

涂装分享平台是一个围绕“涂装作品展示、视频分享、用户互动、内容审核、客服消息和成就系统”构建的内容社区项目。

项目采用前后端分离架构：

- 前端使用 Vue 3、Pinia、Vue Router、Element Plus、Axios 和 Vite。
- 后端使用 FastAPI、SQLAlchemy、SQLite、JWT 和 Pydantic v1。
- 数据库固定使用 backend/painting_share.db。
- 上传文件固定保存到 backend/app/uploads。

平台支持用户注册登录、作品上传、视频上传、评论、追评、点赞、收藏、弹幕、站内通知、客服消息、后台审核、用户活动统计和成就系统等功能。

这个项目可以作为 Web 全栈、Python 后端、数据平台、内容社区和后台管理系统方向的作品集项目。


二、功能截图
------------

截图文件保存在：

README_assets/screenshots

当前已包含以下截图：

1. 首页

   README_assets/screenshots/01-home.png

   ![首页](README_assets/screenshots/01-home.png)

   展示平台首页、导航栏、首页主视觉和最新作品区域。

2. 作品广场

   README_assets/screenshots/02-paintings.png

   ![作品广场](README_assets/screenshots/02-paintings.png)

   展示作品列表页、分类筛选和搜索入口。

3. 视频展示页

   README_assets/screenshots/03-videos.png

   ![视频展示页](README_assets/screenshots/03-videos.png)

   展示视频内容入口，用于访问视频列表、视频播放和弹幕功能。

4. 登录页

   README_assets/screenshots/04-login.png

   ![登录页](README_assets/screenshots/04-login.png)

   展示暗色游戏风登录界面、验证码、动态背景和登录表单。

5. 注册页

   README_assets/screenshots/05-register.png

   ![注册页](README_assets/screenshots/05-register.png)

   展示用户注册页面，包括用户名、邮箱、密码和确认密码表单。

6. 后端 API 文档

   README_assets/screenshots/06-api-docs.png

   ![后端 API 文档](README_assets/screenshots/06-api-docs.png)

   展示 FastAPI 自动生成的 Swagger API 文档页面。


三、主要功能
------------

1. 用户系统

- 用户注册
- 用户登录
- JWT 鉴权
- 当前用户信息获取
- 用户资料编辑
- 头像上传
- 密码修改
- 普通用户、客服和管理员角色区分

2. 作品系统

- 创建涂装作品
- 上传作品图片
- 编辑作品信息
- 删除作品
- 作品广场展示
- 作品详情页
- 作品浏览量统计
- 作品审核状态管理
- 支持网盘链接和提取码字段

3. 视频系统

- 上传视频
- 上传视频封面
- 视频列表展示
- 视频详情播放
- Switch 风格视频播放器
- 视频浏览量统计
- 视频审核状态管理
- 视频弹幕发送和展示
- 弹幕字体、轨道和动画展示优化

4. 评论系统

- 对作品发表评论
- 查看作品评论列表
- 删除评论
- 评论追评
- 评论点赞
- 评论作者信息展示

5. 收藏和点赞

- 收藏作品
- 收藏视频
- 取消收藏
- 查询收藏状态
- 查看我的收藏
- 作品点赞
- 评论点赞

6. 客服系统

- 用户发送客服消息
- 客服或管理员回复消息
- 消息轮询
- 客服页面展示
- 支持消息发送者区分

7. 审核后台

- 管理员或客服查看待审核作品
- 管理员或客服查看待审核视频
- 审核通过
- 封禁内容
- 设置为待审核
- 审核列表展示作者名称

8. 站内通知

- 收藏通知
- 成就解锁通知
- 未读数量统计
- 标记单条通知已读
- 标记全部通知已读

9. 用户活动统计

- 记录登录
- 每日签到
- 查询签到状态
- 获取活动日历数据
- 统计签到、登录和发布行为

10. 用户成就系统

- 登录天数成就
- 发布次数成就
- 收藏数量成就
- 视频观看量成就
- 成就进度展示
- 成就解锁通知
- 个人成就页展示


四、技术栈
----------

前端：

- Vue 3
- Vite
- Pinia
- Vue Router
- Element Plus
- Axios
- CSS / Scoped CSS

后端：

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- Pydantic v1
- python-jose
- passlib
- python-multipart

数据库：

- SQLite
- 固定路径：backend/painting_share.db

上传目录：

- 固定路径：backend/app/uploads
- 头像目录：backend/app/uploads/avatars


五、项目目录结构
----------------

```
painting-share/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   └── user.py
│   │   ├── routes/
│   │   │   ├── achievements.py
│   │   │   ├── activities.py
│   │   │   ├── comment_likes.py
│   │   │   ├── comment_replies.py
│   │   │   ├── comments.py
│   │   │   ├── danmaku.py
│   │   │   ├── favorites.py
│   │   │   ├── likes.py
│   │   │   ├── notifications.py
│   │   │   ├── paintings.py
│   │   │   ├── support.py
│   │   │   ├── users.py
│   │   │   └── videos.py
│   │   ├── schemas/
│   │   │   ├── activity.py
│   │   │   ├── comment.py
│   │   │   ├── comment_like.py
│   │   │   ├── comment_reply.py
│   │   │   ├── danmaku.py
│   │   │   ├── like.py
│   │   │   ├── painting.py
│   │   │   ├── support.py
│   │   │   ├── user.py
│   │   │   └── video.py
│   │   ├── utils/
│   │   │   ├── auth.py
│   │   │   ├── file_handler.py
│   │   │   └── password.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   └── main.py
│   ├── painting_share.db
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── router/
│   │   ├── stores/
│   │   ├── utils/
│   │   └── views/
│   ├── package.json
│   └── vite.config.js
├── README_assets/
│   └── screenshots/
├── .gitignore
├── README.md
└── README.txt
```


六、后端启动
------------

进入 backend 目录：

cd backend

安装依赖：

pip install -r requirements.txt

启动后端：

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

后端访问地址：

http://localhost:8000

API 文档：

http://localhost:8000/docs


七、前端启动
------------

进入 frontend 目录：

cd frontend

安装依赖：

npm install

启动前端：

npm run dev

如果需要指定端口：

npx vite --host 127.0.0.1 --port 3000

前端访问地址：

http://localhost:3000

如果未指定端口，Vite 可能默认运行在：

http://localhost:5173


八、数据库说明
--------------

项目使用 SQLite。

当前数据库固定路径为：

backend/painting_share.db

配置文件：

backend/app/database.py

核心配置：

DB_PATH = BACKEND_DIR / "painting_share.db"
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

这样无论从哪个目录启动后端，项目都会连接同一个数据库文件。

主要数据表包括：

- users
- paintings
- videos
- comments
- comment_replies
- likes
- comment_likes
- favorites
- notifications
- support_messages
- user_activities
- user_achievements
- danmakus


九、上传目录说明
----------------

项目上传目录固定为：

backend/app/uploads

头像目录固定为：

backend/app/uploads/avatars

配置文件：

backend/app/utils/file_handler.py

静态资源挂载位置：

backend/app/main.py

核心配置：

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

前端访问上传文件时使用：

/uploads/文件名
/uploads/avatars/头像文件名


十、API 模块
------------

后端 API 按业务拆分到 routes 目录。

主要接口模块：

1. users.py

- 用户注册
- 用户登录
- 获取当前用户
- 更新用户资料
- 上传头像
- 修改密码

2. paintings.py

- 创建作品
- 上传作品图片
- 获取作品列表
- 获取我的作品
- 获取作品详情
- 更新作品
- 删除作品
- 审核作品

3. videos.py

- 创建视频
- 上传视频
- 获取视频列表
- 获取我的视频
- 获取视频详情
- 更新视频
- 删除视频
- 审核视频

4. comments.py

- 创建评论
- 获取作品评论
- 删除评论

5. comment_replies.py

- 创建追评
- 获取追评
- 删除追评

6. favorites.py

- 添加收藏
- 取消收藏
- 查询收藏状态
- 收藏列表
- 收藏数量统计

7. support.py

- 发送客服消息
- 获取客服消息
- 管理员或客服回复消息

8. activities.py

- 每日签到
- 登录记录
- 获取活动统计
- 获取公开活动统计

9. achievements.py

- 获取成就统计
- 获取已解锁成就
- 获取全部成就
- 检查并解锁成就

10. notifications.py

- 获取通知列表
- 获取未读数量
- 标记通知已读
- 全部标记已读

11. danmaku.py

- 发送弹幕
- 获取视频弹幕


十一、前端页面
--------------

主要页面位于：

frontend/src/views

页面包括：

- Home.vue：首页
- Login.vue：登录页
- Register.vue：注册页
- Paintings.vue：作品广场
- PaintingDetail.vue：作品详情
- CreatePainting.vue：创建作品
- EditPainting.vue：编辑作品
- MyPaintings.vue：我的作品
- Videos.vue：视频列表与播放弹窗
- VideoDetail.vue：视频详情
- CreateVideo.vue：上传视频
- Profile.vue：个人中心
- Favorites.vue：我的收藏
- SupportAdmin.vue：客服与审核后台
- Achievements.vue：我的成就


十二、项目亮点
--------------

1. 功能链路完整

项目覆盖用户、内容、互动、审核、通知、客服和成就系统，具备完整内容社区雏形。

2. 前后端分离

前端通过 Axios 调用后端 RESTful API，后端使用 FastAPI 提供接口。

3. 用户行为统计

系统记录登录、签到、发布、收藏、视频观看等行为，并用于成就系统统计。

4. 成就系统

根据登录天数、发布数量、收藏数量和视频观看量自动解锁成就，并生成通知。

5. 审核后台

管理员或客服可以审核作品和视频，适合展示后台管理能力。

6. 视频弹幕功能

视频页支持弹幕展示，并对弹幕字体、轨道和动画做了优化。

7. 工程问题修复

项目已处理数据库路径固定、上传路径固定、Pydantic v1 兼容、深色主题适配、部分接口 500 问题等工程细节。


十三、适合作品集展示的描述
--------------------------

项目名称可以写为：

基于 FastAPI + Vue3 的内容社区与用户行为统计平台

项目描述：

本项目是一个前后端分离的内容社区系统，支持作品和视频发布、评论收藏、弹幕互动、内容审核、客服消息、站内通知和用户成就系统。后端使用 FastAPI 和 SQLAlchemy 构建 RESTful API，前端使用 Vue3、Pinia 和 Element Plus 实现页面交互。项目通过用户登录天数、发布次数、收藏数量和视频观看量构建用户行为统计，并基于统计结果自动解锁成就。

可突出能力：

- Python 后端开发
- FastAPI 接口设计
- SQLAlchemy 数据建模
- Vue3 前端开发
- 前后端联调
- 用户认证和角色权限
- 文件上传和静态资源管理
- 数据统计和成就系统
- 内容审核后台


十四、当前状态
--------------

当前项目已经完成：

- 后端可正常导入
- 前端可正常构建
- 数据库路径已固定
- 上传目录已固定
- Pydantic 已降级到 v1 兼容写法
- README 功能截图已生成

前端构建命令：

npm run build

后端导入检查命令：

python -c "import app.main; print('backend import ok')"


十五、后续优化建议
------------------

1. 引入 Alembic 管理数据库迁移。
2. 将 models/user.py 拆分为多个模型文件。
3. 将成就、通知、审核逻辑抽离为 service 层。
4. 统一前端 API 请求，不再混用 axios 直连。
5. 将 Element Plus 暗色主题覆盖统一整理为全局样式。
6. 增加上传文件真实类型检测和图片大小限制。
7. 增加接口测试和关键业务测试。
8. 前端构建结果较大，可使用路由懒加载和分包优化。
9. 增加线上部署说明。
10. 增加项目演示账号和演示数据。


十六、常见问题
--------------

1. 为什么有两个数据库文件？

项目早期使用相对路径 sqlite:///./painting_share.db，后端从不同目录启动时可能生成多个数据库。当前已固定为 backend/painting_share.db。

2. 为什么上传文件有时找不到？

早期上传目录使用相对路径 uploads，当前已固定为 backend/app/uploads。

3. 为什么之前接口出现 500？

主要原因包括 Pydantic v1/v2 写法混用、数据库表结构不一致、Schema 未开启 ORM 序列化等。当前已统一为 Pydantic v1 兼容写法。

4. 为什么前端截图里作品和视频为空？

当前截图基于本地运行环境生成，数据库中公开且审核通过的作品或视频数量可能为空。上传并审核通过内容后，作品广场和视频页会显示对应卡片。

5. 如何查看数据库？

推荐使用 DB Browser for SQLite 打开：

backend/painting_share.db


十七、运行顺序
--------------

1. 启动后端

cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

2. 启动前端

cd frontend
npm run dev

3. 打开前端页面

http://localhost:3000

或：

http://localhost:5173

4. 打开 API 文档

http://localhost:8000/docs


十八、作者说明
--------------

该项目适合用于展示大一阶段的 Web 全栈开发能力、Python 后端基础、数据库建模能力和前后端联调能力。项目仍处于持续完善阶段，后续可继续向数据平台、内容社区、后台管理系统或金融科技项目方向扩展。
