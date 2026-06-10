# routes/support.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User, SupportMessage
from app.schemas.support import SupportMessageCreate, SupportMessageResponse
from app.dependencies import get_current_user
from typing import List
import random

router = APIRouter(prefix="/api/support", tags=["客服支持"])

# 预设的快捷回复
QUICK_REPLIES = [
    {"id": 1, "content": "如何上传作品？", "category": "usage"},
    {"id": 2, "content": "账号登录问题", "category": "account"},
    {"id": 3, "content": "作品审核需要多久？", "category": "review"},
    {"id": 4, "content": "如何修改个人信息？", "category": "account"},
    {"id": 5, "content": "平台使用规则是什么？", "category": "rules"},
]

# 预设的表情包
EMOJIS = [
    {"id": "smile", "emoji": "😊", "name": "微笑"},
    {"id": "laugh", "emoji": "😂", "name": "大笑"},
    {"id": "love", "emoji": "❤️", "name": "爱心"},
    {"id": "thumbsup", "emoji": "👍", "name": "点赞"},
    {"id": "thinking", "emoji": "🤔", "name": "思考"},
    {"id": "sad", "emoji": "😢", "name": "伤心"},
    {"id": "angry", "emoji": "😠", "name": "生气"},
    {"id": "celebrate", "emoji": "🎉", "name": "庆祝"},
]


@router.post("/messages", response_model=SupportMessageResponse, summary="发送客服消息")
def send_message(
        message_data: SupportMessageCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """发送客服消息"""
    # 保存用户消息
    new_message = SupportMessage(
        user_id=current_user.id,
        message_content=message_data.message_content,
        message_type=message_data.message_type,
        sender="user"
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    # 生成微信风格的客服回复
    auto_replies = generate_wechat_style_replies(message_data.message_content)

    # 发送多条客服回复（模拟微信对话）
    last_reply = None
    for i, reply_content in enumerate(auto_replies):
        reply_message = SupportMessage(
            user_id=current_user.id,
            message_content=reply_content,
            message_type="text",
            sender="support"
        )
        db.add(reply_message)
        db.commit()
        db.refresh(reply_message)
        last_reply = reply_message

    # 返回最后一条客服回复，如果没有则返回用户消息
    return last_reply if last_reply else new_message


@router.get("/messages", response_model=List[SupportMessageResponse], summary="获取当前用户消息")
def get_messages(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """获取用户的客服消息历史"""
    messages = db.query(SupportMessage).filter(
        SupportMessage.user_id == current_user.id
    ).order_by(SupportMessage.created_at.asc()).all()
    return messages


@router.get("/conversations", summary="获取所有对话列表")
def get_conversations(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """客服获取所有用户的对话列表（仅客服可用）"""
    if current_user.role not in ["admin", "support"]:
        raise HTTPException(status_code=403, detail="无权访问")

    # 获取所有有过对话的用户
    conversations = db.query(
        SupportMessage.user_id,
        User.username,
        User.email,
        func.max(SupportMessage.created_at).label('last_message_time'),
        func.count(SupportMessage.id).label('message_count')
    ).join(User, SupportMessage.user_id == User.id).group_by(
        SupportMessage.user_id, User.username, User.email
    ).order_by(func.max(SupportMessage.created_at).desc()).all()

    return [
        {
            "user_id": conv.user_id,
            "username": conv.username,
            "email": conv.email,
            "last_message_time": conv.last_message_time.isoformat() if conv.last_message_time else None,
            "message_count": conv.message_count
        }
        for conv in conversations
    ]


@router.get("/messages/{user_id}", response_model=List[SupportMessageResponse], summary="获取指定用户消息")
def get_user_messages(
        user_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """客服查看指定用户的对话记录（仅客服可用）"""
    if current_user.role not in ["admin", "support"]:
        raise HTTPException(status_code=403, detail="无权访问")

    # 检查用户是否存在
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    messages = db.query(SupportMessage).filter(
        SupportMessage.user_id == user_id
    ).order_by(SupportMessage.created_at.asc()).all()
    return messages


@router.post("/messages/{user_id}", response_model=SupportMessageResponse, summary="向用户发送消息")
def send_message_to_user(
        user_id: int,
        message_data: SupportMessageCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """客服向指定用户发送消息（仅客服可用）"""
    if current_user.role not in ["admin", "support"]:
        raise HTTPException(status_code=403, detail="无权访问")

    # 检查用户是否存在
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 保存客服消息
    new_message = SupportMessage(
        user_id=user_id,
        sender_id=current_user.id,
        message_content=message_data.message_content,
        message_type=message_data.message_type,
        sender="support"
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message


@router.get("/quick-replies", summary="获取快捷回复列表")
def get_quick_replies():
    """获取快捷回复列表"""
    return QUICK_REPLIES


@router.get("/emojis", summary="获取表情包列表")
def get_emojis():
    """获取表情包列表"""
    return EMOJIS


def generate_wechat_style_replies(user_message: str) -> list:
    """根据用户消息生成微信风格的客服回复（支持多条回复）"""
    user_message_lower = user_message.lower()

    # 微信开场白列表
    greetings = [
        "您好呀~ 👋",
        "嗨~ 在的在的！😊",
        "收到收到~ ",
        "您好！很高兴为您服务~ ‍♀️",
        "哈喽~ 请问有什么可以帮您的？✨"
    ]

    # 微信结束语列表
    endings = [
        "还有其他问题吗？😊",
        "如果还有疑问随时问我哦~ 💬",
        "希望能帮到您！有问题随时找我~ 🌟",
        "还有什么需要帮忙的吗？",
        "祝您使用愉快~ 🎉"
    ]

    replies = []

    if "上传" in user_message_lower or "发布" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "关于上传作品的步骤：\n\n1️⃣ 点击首页的【发布作品】按钮\n2️⃣ 填写作品信息（标题、描述、标签等）\n3️ 上传图片（支持 jpg、png 格式）\n4️ 点击提交即可~")
        replies.append("💡 小贴士：图片大小建议不超过 5MB，这样可以上传更快哦！")
        replies.append(random.choice(endings))

    elif "登录" in user_message_lower or "账号" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "遇到登录问题啦？别着急~ 让我帮您看看：\n\n✅ 检查用户名和密码是否正确\n✅ 注意区分大小写哦\n✅ 如果忘记密码，可以点击【忘记密码】进行重置")
        replies.append("如果还是登录不了，可以告诉我具体情况，我帮您进一步排查~ 🔍")
        replies.append(random.choice(endings))

    elif "审核" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "作品审核时间说明：\n\n⏰ 通常需要 1-2 个工作日\n📝 我们会检查作品是否符合社区规范\n📬 审核结果会通过站内消息通知您")
        replies.append("请耐心等待哦~ 我们会尽快处理您的作品！💪")
        replies.append(random.choice(endings))

    elif "修改" in user_message_lower and "信息" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "修改个人信息的步骤：\n\n1️ 点击导航栏的用户头像\n2️⃣ 选择【个人中心】\n3️⃣ 点击【编辑资料】\n4️⃣ 修改后保存即可~")
        replies.append("🎨 可以修改的内容包括：头像、昵称、个人简介等")
        replies.append(random.choice(endings))

    elif "规则" in user_message_lower or "规范" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "平台使用规则如下：\n\n✅ 必须是原创内容\n❌ 禁止发布违法、色情、暴力等不良信息\n✅ 尊重他人知识产权\n✅ 遵守社区文明公约")
        replies.append(" 详细规则请查看用户协议，感谢您的理解与配合~ 🙏")
        replies.append(random.choice(endings))

    elif "你好" in user_message_lower or "您好" in user_message_lower or "嗨" in user_message_lower:
        replies.append(random.choice(greetings))
        replies.append(
            "我是客服小助手，很高兴为您服务！😊\n\n我可以帮您解答：\n• 作品上传问题\n• 账号相关问题\n• 平台使用规则\n• 其他疑问")
        replies.append("请问有什么可以帮您的呢？💬")

    elif "谢谢" in user_message_lower or "感谢" in user_message_lower:
        replies.append("不客气哦~ ")
        replies.append("能帮到您就好！如果还有其他问题，随时找我哈~ 💖")
        replies.append("祝您有愉快的一天！✨")

    else:
        replies.append(random.choice(greetings))
        replies.append("收到您的消息啦~ 📩")
        replies.append(
            "您的问题我已经记录下来了，我们的客服团队会尽快为您详细解答。\n\n您也可以先看看常见问题，说不定能找到答案哦~ ")
        replies.append(random.choice(endings))

    return replies
