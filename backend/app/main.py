import os
import psutil
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from app.database import engine, Base, DB_PATH
from app.utils.file_handler import UPLOAD_DIR
from app.models.user import User, Painting, Comment, Like, SupportMessage, Favorite, Notification, UserAchievement
from app.routes.users import router as users_router
from app.routes.paintings import router as paintings_router
from app.routes.comments import router as comments_router
from app.routes.likes import router as likes_router
from app.routes.support import router as support_router
from app.routes.comment_replies import router as comment_replies_router
from app.routes.comment_likes import router as comment_likes_router
from app.routes.activities import router as activities_router
from app.routes.achievements import router as achievements_router
from app.routes.videos import router as videos_router
from app.routes.danmaku import router as danmaku_router
from app.routes.favorites import router as favorites_router
from app.routes.notifications import router as notifications_router

def _format_uptime(seconds):
    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    parts = []
    if days > 0: parts.append(f"{days}天")
    if hours > 0: parts.append(f"{hours}小时")
    if minutes > 0: parts.append(f"{minutes}分")
    parts.append(f"{secs}秒")
    return " ".join(parts)

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="涂装分享网站API",
    description="涂装作品分享平台后端接口",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url="/redoc"
)

# ========== 自定义 Swagger UI（含监控面板） ==========

@app.get("/docs", include_in_schema=False)
def custom_swagger_ui(request: Request):
    swagger_html = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>涂装分享网站API - Swagger UI</title>
    <link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
    <style>
        .monitor-panel {
            position: fixed;
            top: 10px;
            right: 10px;
            z-index: 9999;
            background: rgba(26, 26, 46, 0.95);
            border: 1px solid rgba(29, 209, 161, 0.4);
            border-radius: 12px;
            padding: 16px 20px;
            color: #e0e0e0;
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            font-size: 13px;
            min-width: 280px;
            box-shadow: 0 4px 24px rgba(0,0,0,0.4), 0 0 12px rgba(29,209,161,0.15);
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }
        .monitor-panel:hover {
            border-color: rgba(29, 209, 161, 0.7);
            box-shadow: 0 4px 24px rgba(0,0,0,0.4), 0 0 20px rgba(29,209,161,0.25);
        }
        .monitor-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 1px solid rgba(29, 209, 161, 0.2);
        }
        .monitor-title {
            font-size: 14px;
            font-weight: 700;
            color: #1dd1a1;
            display: flex;
            align-items: center;
            gap: 6px;
        }
        .monitor-title::before { content: "\1F4CA"; }
        .monitor-toggle {
            background: none;
            border: 1px solid rgba(29,209,161,0.3);
            color: #1dd1a1;
            cursor: pointer;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            transition: all 0.2s;
        }
        .monitor-toggle:hover { background: rgba(29,209,161,0.15); }
        .monitor-body { display: block; }
        .monitor-body.collapsed { display: none; }
        .monitor-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 5px 0;
        }
        .monitor-label { color: #999; font-size: 12px; }
        .monitor-value { font-weight: 600; font-size: 13px; }
        .monitor-value.green { color: #1dd1a1; }
        .monitor-value.yellow { color: #feca57; }
        .monitor-value.red { color: #ff6b6b; }
        .monitor-bar {
            width: 100%; height: 6px;
            background: rgba(255,255,255,0.08);
            border-radius: 3px; margin-top: 4px; overflow: hidden;
        }
        .monitor-bar-fill {
            height: 100%; border-radius: 3px;
            transition: width 0.6s ease, background 0.6s ease;
        }
        .monitor-bar-fill.green { background: linear-gradient(90deg, #1dd1a1, #10ac84); }
        .monitor-bar-fill.yellow { background: linear-gradient(90deg, #feca57, #ff9f43); }
        .monitor-bar-fill.red { background: linear-gradient(90deg, #ff6b6b, #ee5a24); }
        .monitor-section { margin-bottom: 10px; }
        .monitor-section:last-child { margin-bottom: 0; }
        .monitor-section-title {
            font-size: 11px; color: #666;
            text-transform: uppercase; letter-spacing: 1px; margin-bottom: 4px;
        }
        .monitor-dot {
            display: inline-block; width: 6px; height: 6px;
            border-radius: 50%; margin-right: 6px;
            animation: pulse 2s infinite;
        }
        .monitor-dot.online { background: #1dd1a1; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
        .monitor-error { color: #ff6b6b; font-size: 12px; text-align: center; padding: 8px; }
        .monitor-reload-btn {
            background: rgba(29,209,161,0.15);
            border: 1px solid rgba(29,209,161,0.3);
            color: #1dd1a1; cursor: pointer;
            padding: 3px 10px; border-radius: 4px;
            font-size: 11px; margin-top: 8px; width: 100%;
            transition: all 0.2s;
        }
        .monitor-reload-btn:hover { background: rgba(29,209,161,0.25); }

        /* ===== Swagger UI 美化 ===== */
        /* 整体背景 */
        body { background: #0f0f1a !important; }
        .swagger-ui { background: #0f0f1a !important; color: #e0e0e0 !important; }

        /* 顶部标题栏 */
        .swagger-ui .topbar { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%) !important; border-bottom: 2px solid rgba(29,209,161,0.3) !important; }
        .swagger-ui .topbar .download-url-wrapper input[type=text] { background: rgba(255,255,255,0.08) !important; color: #1dd1a1 !important; border: 1px solid rgba(29,209,161,0.3) !important; }
        .swagger-ui .topbar .download-url-wrapper .download-url-button { background: rgba(29,209,161,0.2) !important; color: #1dd1a1 !important; border: 1px solid rgba(29,209,161,0.4) !important; }

        /* 信息区域 */
        .swagger-ui .info { margin: 20px 0 !important; }
        .swagger-ui .info .title { color: #1dd1a1 !important; font-size: 28px !important; text-shadow: 0 0 12px rgba(29,209,161,0.3); }
        .swagger-ui .info .base-url { color: #888 !important; }
        .swagger-ui .info a { color: #1dd1a1 !important; }

        /* API 分组标签 - 彩色卡片 */
        .swagger-ui .opblock-tag { background: linear-gradient(135deg, rgba(26,26,46,0.9), rgba(22,33,62,0.9)) !important; border-radius: 10px !important; padding: 12px 18px !important; margin: 8px 0 !important; border: 1px solid rgba(255,255,255,0.06) !important; transition: all 0.3s ease; cursor: pointer; }
        .swagger-ui .opblock-tag:hover { border-color: rgba(29,209,161,0.3) !important; box-shadow: 0 4px 16px rgba(0,0,0,0.3), 0 0 8px rgba(29,209,161,0.1); transform: translateX(4px); }
        .swagger-ui .opblock-tag-section { margin-bottom: 16px !important; }
        .swagger-ui .opblock-tag small { color: #888 !important; font-size: 12px !important; }

        /* 各分组颜色标识 */
        .swagger-ui .opblock-tag[data-tag="用户管理"] { border-left: 4px solid #3498db !important; }
        .swagger-ui .opblock-tag[data-tag="用户管理"] .opblock-tag-no-desc { color: #3498db !important; }
        .swagger-ui .opblock-tag[data-tag="涂装作品"] { border-left: 4px solid #e74c3c !important; }
        .swagger-ui .opblock-tag[data-tag="涂装作品"] .opblock-tag-no-desc { color: #e74c3c !important; }
        .swagger-ui .opblock-tag[data-tag="评论管理"] { border-left: 4px solid #9b59b6 !important; }
        .swagger-ui .opblock-tag[data-tag="评论管理"] .opblock-tag-no-desc { color: #9b59b6 !important; }
        .swagger-ui .opblock-tag[data-tag="点赞管理"] { border-left: 4px solid #f39c12 !important; }
        .swagger-ui .opblock-tag[data-tag="点赞管理"] .opblock-tag-no-desc { color: #f39c12 !important; }
        .swagger-ui .opblock-tag[data-tag="客服支持"] { border-left: 4px solid #1abc9c !important; }
        .swagger-ui .opblock-tag[data-tag="客服支持"] .opblock-tag-no-desc { color: #1abc9c !important; }
        .swagger-ui .opblock-tag[data-tag="系统监控"] { border-left: 4px solid #1dd1a1 !important; }
        .swagger-ui .opblock-tag[data-tag="系统监控"] .opblock-tag-no-desc { color: #1dd1a1 !important; }
        .swagger-ui .opblock-tag[data-tag="default"] { border-left: 4px solid #7f8c8d !important; }
        .swagger-ui .opblock-tag[data-tag="default"] .opblock-tag-no-desc { color: #7f8c8d !important; }

        /* 操作卡片 */
        .swagger-ui .opblock { border-radius: 10px !important; margin: 6px 0 !important; border: 1px solid rgba(255,255,255,0.05) !important; background: rgba(26,26,46,0.6) !important; }
        .swagger-ui .opblock .opblock-summary { border-radius: 10px !important; padding: 12px 16px !important; }
        .swagger-ui .opblock .opblock-summary-method { border-radius: 6px !important; font-weight: 700 !important; font-size: 12px !important; padding: 4px 10px !important; min-width: 60px !important; text-align: center !important; }
        .swagger-ui .opblock .opblock-summary-path { color: #ccc !important; font-size: 14px !important; }
        .swagger-ui .opblock .opblock-summary-description { color: #999 !important; font-size: 13px !important; }

        /* HTTP 方法颜色 */
        .swagger-ui .opblock.opblock-get .opblock-summary-method { background: linear-gradient(135deg, #3498db, #2980b9) !important; }
        .swagger-ui .opblock.opblock-post .opblock-summary-method { background: linear-gradient(135deg, #2ecc71, #27ae60) !important; }
        .swagger-ui .opblock.opblock-put .opblock-summary-method { background: linear-gradient(135deg, #f39c12, #e67e22) !important; }
        .swagger-ui .opblock.opblock-delete .opblock-summary-method { background: linear-gradient(135deg, #e74c3c, #c0392b) !important; }
        .swagger-ui .opblock.opblock-patch .opblock-summary-method { background: linear-gradient(135deg, #9b59b6, #8e44ad) !important; }

        /* 展开内容区域 */
        .swagger-ui .opblock .opblock-body { background: rgba(15,15,26,0.5) !important; border-top: 1px solid rgba(255,255,255,0.05) !important; }
        .swagger-ui .opblock .opblock-section-header { background: rgba(26,26,46,0.8) !important; border-bottom: 1px solid rgba(255,255,255,0.05) !important; }
        .swagger-ui .opblock .opblock-section-header h4 { color: #ccc !important; }
        .swagger-ui .opblock .opblock-description-wrapper p { color: #aaa !important; }

        /* 参数表格 */
        .swagger-ui table tbody tr td { color: #bbb !important; border-bottom: 1px solid rgba(255,255,255,0.05) !important; }
        .swagger-ui table thead tr th { color: #1dd1a1 !important; border-bottom: 2px solid rgba(29,209,161,0.3) !important; }
        .swagger-ui .parameter__name { color: #ddd !important; }
        .swagger-ui .parameter__type { color: #1dd1a1 !important; }

        /* 响应区域 */
        .swagger-ui .responses-inner h4, .swagger-ui .responses-inner h5 { color: #ccc !important; }
        .swagger-ui .response-col_status { color: #1dd1a1 !important; font-weight: 700 !important; }
        .swagger-ui .response-col_description { color: #aaa !important; }
        .swagger-ui .response-col_links { color: #888 !important; }

        /* 模型/Schema */
        .swagger-ui .model-box { background: rgba(26,26,46,0.6) !important; border: 1px solid rgba(255,255,255,0.06) !important; border-radius: 8px !important; }
        .swagger-ui .model-title { color: #1dd1a1 !important; }
        .swagger-ui .prop-type { color: #f39c12 !important; }
        .swagger-ui .prop-format { color: #888 !important; }

        /* 按钮 */
        .swagger-ui .btn { border-radius: 6px !important; }
        .swagger-ui .btn.authorize { background: rgba(29,209,161,0.15) !important; border: 1px solid rgba(29,209,161,0.3) !important; color: #1dd1a1 !important; }
        .swagger-ui .btn.execute { background: linear-gradient(135deg, #1dd1a1, #10ac84) !important; color: #fff !important; border: none !important; }

        /* 输入框 */
        .swagger-ui input[type=text], .swagger-ui textarea, .swagger-ui select { background: rgba(255,255,255,0.06) !important; border: 1px solid rgba(255,255,255,0.1) !important; color: #ddd !important; border-radius: 6px !important; }
        .swagger-ui input[type=text]:focus, .swagger-ui textarea:focus, .swagger-ui select:focus { border-color: rgba(29,209,161,0.5) !important; outline: none !important; box-shadow: 0 0 8px rgba(29,209,161,0.15); }

        /* 代码块 */
        .swagger-ui .microlight { background: rgba(0,0,0,0.3) !important; border-radius: 6px !important; color: #1dd1a1 !important; }

        /* Schemas 区域 */
        .swagger-ui section.models { border: 1px solid rgba(255,255,255,0.06) !important; border-radius: 10px !important; background: rgba(26,26,46,0.5) !important; }
        .swagger-ui section.models h4 { color: #ccc !important; }
        .swagger-ui section.models .model-container { background: rgba(15,15,26,0.4) !important; border-radius: 8px !important; margin: 6px 0 !important; }

        /* 滚动条 */
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #0f0f1a; }
        ::-webkit-scrollbar-thumb { background: rgba(29,209,161,0.3); border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: rgba(29,209,161,0.5); }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <div class="monitor-panel" id="monitorPanel">
        <div class="monitor-header">
            <span class="monitor-title">系统监控</span>
            <button class="monitor-toggle" onclick="toggleMonitor()">收起</button>
        </div>
        <div class="monitor-body" id="monitorBody">
            <div id="monitorContent">
                <div style="text-align:center;color:#999;padding:10px;">加载中...</div>
            </div>
            <button class="monitor-reload-btn" onclick="loadStats()">刷新数据</button>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-standalone-preset.js"></script>
    <script>
    var schemaNameMap = {
        "UserCreate": "用户创建",
        "UserUpdate": "用户更新",
        "UserBrief": "用户简要信息",
        "UserResponse": "用户响应",
        "Token": "登录令牌",
        "PaintingCreate": "作品创建",
        "PaintingUpdate": "作品更新",
        "PaintingResponse": "作品响应",
        "CommentCreate": "评论创建",
        "CommentResponse": "评论响应",
        "LikeCreate": "点赞创建",
        "LikeResponse": "点赞响应",
        "SupportMessageCreate": "客服消息创建",
        "SupportMessageResponse": "客服消息响应",
        "HTTPValidationError": "请求验证错误",
        "ValidationError": "验证错误",
        "Body_create_painting_with_image_api_paintings_upload_post": "创建作品请求体（含图片）",
        "Body_login_api_users_login_post": "登录请求体",
        "Body_update_painting_with_image_api_paintings__painting_id__upload_put": "更新作品请求体（含图片）",
        "Body_upload_avatar_api_users_avatar_post": "上传头像请求体"
    };
    function translateSchemas(obj) {
        if (typeof obj !== 'object' || obj === null) return obj;
        if (Array.isArray(obj)) {
            return obj.map(translateSchemas);
        }
        var result = {};
        for (var key in obj) {
            if (key === "$ref" && typeof obj[key] === "string") {
                var refParts = obj[key].split("/");
                var lastPart = refParts[refParts.length - 1];
                if (schemaNameMap[lastPart]) {
                    result[key] = obj[key];
                    result["x-ref-name"] = schemaNameMap[lastPart];
                } else {
                    result[key] = obj[key];
                }
            } else if (key === "schemas" && typeof obj[key] === "object") {
                result[key] = {};
                for (var schemaKey in obj[key]) {
                    var newKey = schemaNameMap[schemaKey] || schemaKey;
                    result[key][newKey] = translateSchemas(obj[key][schemaKey]);
                }
            } else {
                result[key] = translateSchemas(obj[key]);
            }
        }
        return result;
    }
    function translateSchemaNamesInDOM() {
        // 翻译 Schema 标题 (.json-schema-2020-12__title)
        var titles = document.querySelectorAll('.json-schema-2020-12__title');
        titles.forEach(function(title) {
            var text = title.textContent.trim();
            for (var en in schemaNameMap) {
                if (text === en) {
                    title.textContent = schemaNameMap[en];
                    break;
                }
            }
        });
        // 清空 accordion icon 文本，避免与 title 重复显示
        var icons = document.querySelectorAll('.json-schema-2020-12-accordion__icon');
        icons.forEach(function(icon) {
            icon.textContent = "";
        });
        // 同时翻译树形遍历中的其他文本节点
        var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
        var node;
        while (node = walker.nextNode()) {
            var text = node.nodeValue;
            var changed = false;
            for (var en in schemaNameMap) {
                if (text.indexOf(en) !== -1) {
                    text = text.split(en).join(schemaNameMap[en]);
                    changed = true;
                }
            }
            if (changed) node.nodeValue = text;
        }
    }
    window.onload = function() {
        var ui = SwaggerUIBundle({
            url: "/openapi.json",
            dom_id: '#swagger-ui',
            deepLinking: true,
            presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
            layout: "StandaloneLayout",
            persistAuthorization: true,
            onComplete: function() {
                translateSchemaNamesInDOM();
                var target = document.getElementById('swagger-ui');
                if (target && window.MutationObserver) {
                    var observer = new MutationObserver(function(mutations) {
                        translateSchemaNamesInDOM();
                    });
                    observer.observe(target, { childList: true, subtree: true });
                }
            }
        });
        loadStats();
        setInterval(loadStats, 5000);
    };
    function toggleMonitor() {
        var body = document.getElementById('monitorBody');
        var btn = document.querySelector('.monitor-toggle');
        if (body.classList.contains('collapsed')) {
            body.classList.remove('collapsed');
            btn.textContent = '收起';
        } else {
            body.classList.add('collapsed');
            btn.textContent = '展开';
        }
    }
    async function loadStats() {
        try {
            var res = await fetch('/api/system/stats');
            var data = await res.json();
            renderStats(data);
        } catch(e) {
            document.getElementById('monitorContent').innerHTML =
                '<div class="monitor-error">无法连接到监控服务</div>';
        }
    }
    function getColor(p) { return p < 60 ? 'green' : p < 85 ? 'yellow' : 'red'; }
    function renderStats(data) {
        var mem = data.memory, db = data.database, proc = data.process;
        var mc = getColor(mem.percent);
        document.getElementById('monitorContent').innerHTML =
            '<div class="monitor-section">' +
                '<div class="monitor-section-title"><span class="monitor-dot online"></span>系统内存</div>' +
                '<div class="monitor-row"><span class="monitor-label">使用率</span><span class="monitor-value ' + mc + '">' + mem.percent.toFixed(1) + '%</span></div>' +
                '<div class="monitor-bar"><div class="monitor-bar-fill ' + mc + '" style="width:' + mem.percent + '%"></div></div>' +
                '<div class="monitor-row"><span class="monitor-label">已用 / 总计</span><span class="monitor-value" style="font-size:12px">' + mem.used_human + ' / ' + mem.total_human + '</span></div>' +
            '</div>' +
            '<div class="monitor-section">' +
                '<div class="monitor-section-title">数据库</div>' +
                '<div class="monitor-row"><span class="monitor-label">SQLite 大小</span><span class="monitor-value green">' + db.size_human + '</span></div>' +
            '</div>' +
            '<div class="monitor-section">' +
                '<div class="monitor-section-title">进程状态</div>' +
                '<div class="monitor-row"><span class="monitor-label">PID</span><span class="monitor-value" style="font-size:12px">' + proc.pid + '</span></div>' +
                '<div class="monitor-row"><span class="monitor-label">内存占用</span><span class="monitor-value green">' + proc.memory_human + '</span></div>' +
                '<div class="monitor-row"><span class="monitor-label">CPU 占用</span><span class="monitor-value" style="font-size:12px">' + proc.cpu_percent.toFixed(1) + '%</span></div>' +
                '<div class="monitor-row"><span class="monitor-label">运行时间</span><span class="monitor-value" style="font-size:12px">' + proc.uptime_human + '</span></div>' +
            '</div>';
    }
    </script>
</body>
</html>
"""
    return HTMLResponse(content=swagger_html)

# ========== CORS 配置 ==========
_cors_origins_str = os.getenv("CORS_ORIGINS", "")
if _cors_origins_str:
    cors_origins = [origin.strip() for origin in _cors_origins_str.split(",") if origin.strip()]
else:
    cors_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router)
app.include_router(paintings_router)
app.include_router(comments_router)
app.include_router(likes_router)
app.include_router(support_router)
app.include_router(comment_replies_router)
app.include_router(comment_likes_router)
app.include_router(activities_router)
app.include_router(achievements_router)
app.include_router(videos_router)
app.include_router(favorites_router)
app.include_router(notifications_router)
app.include_router(danmaku_router)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

@app.get("/", summary="根路径")
def read_root():
    return {"message": "欢迎使用涂装分享网站API"}

@app.get("/api/test", summary="API测试")
def test_api():
    return {"status": "success", "message": "API运行正常"}

# ========== 系统监控 API ==========

@app.get("/api/system/stats", tags=["系统监控"], summary="获取系统监控数据")
def get_system_stats():
    """获取服务器内存占用和数据库大小"""
    mem = psutil.virtual_memory()
    db_size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
    process = psutil.Process(os.getpid())
    return {
        "memory": {
            "total": mem.total,
            "used": mem.used,
            "available": mem.available,
            "percent": mem.percent,
            "total_human": f"{mem.total / (1024**3):.2f} GB",
            "used_human": f"{mem.used / (1024**3):.2f} GB",
            "available_human": f"{mem.available / (1024**3):.2f} GB",
        },
        "database": {
            "size_bytes": db_size,
            "size_human": f"{db_size / (1024**2):.2f} MB" if db_size > 1048576 else f"{db_size / 1024:.2f} KB",
        },
        "process": {
            "pid": process.pid,
            "cpu_percent": process.cpu_percent(),
            "memory_mb": process.memory_info().rss / (1024**2),
            "memory_human": f"{process.memory_info().rss / (1024**2):.2f} MB",
            "uptime": time.time() - process.create_time(),
            "uptime_human": _format_uptime(time.time() - process.create_time()),
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
