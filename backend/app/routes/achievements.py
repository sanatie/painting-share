# 用户成就系统
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models.user import (
    User,
    Painting,
    Video,
    Favorite,
    UserActivity,
    UserAchievement,
    Notification
)
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/achievements", tags=["用户成就"])


ACHIEVEMENTS = {
    # 登录天数成就
    "login_1": {
        "name": "HELLO",
        "desc": "累计登录1天",
        "category": "login",
        "tier": 1,
        "icon": "sunrise",
        "threshold": 1
    },
    "login_10": {
        "name": "HODE  ON",
        "desc": "累计登录10天",
        "category": "login",
        "tier": 2,
        "icon": "clock",
        "threshold": 10
    },
    "login_50": {
        "name": "GREAT  AGAIN",
        "desc": "累计登录50天",
        "category": "login",
        "tier": 3,
        "icon": "star",
        "threshold": 50
    },
    "login_100": {
        "name": "OLD  SCHOOL",
        "desc": "累计登录100天",
        "category": "login",
        "tier": 4,
        "icon": "medal",
        "threshold": 100
    },

    # 发布次数成就：作品 + 视频
    "publish_1": {
        "name": "初出茅庐",
        "desc": "累计发布1个作品或视频",
        "category": "publish",
        "tier": 1,
        "icon": "brush",
        "threshold": 1
    },
    "publish_5": {
        "name": "渐入佳境",
        "desc": "累计发布5个作品或视频",
        "category": "publish",
        "tier": 2,
        "icon": "palette",
        "threshold": 5
    },
    "publish_10": {
        "name": "涂装达人",
        "desc": "累计发布10个作品或视频",
        "category": "publish",
        "tier": 3,
        "icon": "magic",
        "threshold": 10
    },
    "publish_20": {
        "name": "涂装巨匠",
        "desc": "累计发布20个作品或视频",
        "category": "publish",
        "tier": 4,
        "icon": "crown",
        "threshold": 20
    },
    "publish_50": {
        "name": "创作机器",
        "desc": "累计发布50个作品或视频",
        "category": "publish",
        "tier": 5,
        "icon": "rocket",
        "threshold": 50
    },

    # 收藏数量成就
    "favorite_1": {
        "name": "开始收藏",
        "desc": "累计收藏1个作品或视频",
        "category": "favorite",
        "tier": 1,
        "icon": "star",
        "threshold": 1
    },
    "favorite_5": {
        "name": "收藏爱好者",
        "desc": "累计收藏5个作品或视频",
        "category": "favorite",
        "tier": 2,
        "icon": "star",
        "threshold": 5
    },
    "favorite_20": {
        "name": "收藏家",
        "desc": "累计收藏20个作品或视频",
        "category": "favorite",
        "tier": 3,
        "icon": "trophy",
        "threshold": 20
    },
    "favorite_50": {
        "name": "资深收藏家",
        "desc": "累计收藏50个作品或视频",
        "category": "favorite",
        "tier": 4,
        "icon": "gem",
        "threshold": 50
    },
    "favorite_100": {
        "name": "宝库守护者",
        "desc": "累计收藏100个作品或视频",
        "category": "favorite",
        "tier": 5,
        "icon": "crown",
        "threshold": 100
    },

    # 视频观看量成就：自己发布的视频累计观看量
    "video_view_10": {
        "name": "有人在看",
        "desc": "视频累计观看量达到10",
        "category": "view",
        "tier": 1,
        "icon": "eye",
        "threshold": 10
    },
    "video_view_100": {
        "name": "小有热度",
        "desc": "视频累计观看量达到100",
        "category": "view",
        "tier": 2,
        "icon": "fire",
        "threshold": 100
    },
    "video_view_500": {
        "name": "热门视频作者",
        "desc": "视频累计观看量达到500",
        "category": "view",
        "tier": 3,
        "icon": "flame",
        "threshold": 500
    },
    "video_view_1000": {
        "name": "明星视频作者",
        "desc": "视频累计观看量达到1000",
        "category": "view",
        "tier": 4,
        "icon": "rocket",
        "threshold": 1000
    },
    "video_view_5000": {
        "name": "传奇视频大师",
        "desc": "视频累计观看量达到5000",
        "category": "view",
        "tier": 5,
        "icon": "lightning",
        "threshold": 5000
    },
}


class UserStatsResponse(BaseModel):
    login_days: int
    publish_count: int
    favorite_count: int
    video_view_count: int


def get_user_stats(user_id: int, db: Session) -> dict:
    """获取用户当前成就统计数据"""

    login_days = db.query(func.count(distinct(UserActivity.activity_date))).filter(
        UserActivity.user_id == user_id,
        UserActivity.activity_type == "login"
    ).scalar() or 0

    # 兼容刚注册但还没记录 login 活动的情况
    if login_days < 1:
        login_days = 1

    painting_count = db.query(Painting).filter(
        Painting.owner_id == user_id,
        Painting.status == "active"
    ).count()

    video_count = db.query(Video).filter(
        Video.owner_id == user_id,
        Video.status == "active"
    ).count()

    publish_count = painting_count + video_count

    favorite_count = db.query(Favorite).filter(
        Favorite.user_id == user_id
    ).count()

    video_view_count = db.query(
        func.coalesce(func.sum(Video.view_count), 0)
    ).filter(
        Video.owner_id == user_id
    ).scalar() or 0

    return {
        "login_days": login_days,
        "publish_count": publish_count,
        "favorite_count": favorite_count,
        "video_view_count": video_view_count
    }


def get_stat_value_by_category(stats: dict, category: str) -> int:
    if category == "login":
        return stats.get("login_days", 0)
    if category == "publish":
        return stats.get("publish_count", 0)
    if category == "favorite":
        return stats.get("favorite_count", 0)
    if category == "view":
        return stats.get("video_view_count", 0)
    return 0


def check_and_unlock_achievements(user_id: int, db: Session) -> List[UserAchievement]:
    """检查并解锁新成就"""

    stats = get_user_stats(user_id, db)

    unlocked_ids = set(
        row[0]
        for row in db.query(UserAchievement.achievement_id).filter(
            UserAchievement.user_id == user_id
        ).all()
    )

    new_achievements = []

    for achievement_id, achievement in ACHIEVEMENTS.items():
        if achievement_id in unlocked_ids:
            continue

        category = achievement["category"]
        threshold = achievement["threshold"]
        current_value = get_stat_value_by_category(stats, category)

        if current_value >= threshold:
            new_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement_id,
                achievement_name=achievement["name"],
                achievement_desc=achievement["desc"],
                category=achievement["category"],
                tier=achievement["tier"],
                icon=achievement["icon"]
            )
            db.add(new_achievement)
            new_achievements.append(new_achievement)

            notification = Notification(
                user_id=user_id,
                type="achievement",
                content=f"解锁成就：{achievement['name']} - {achievement['desc']}",
                target_type="achievement",
                target_id=None
            )
            db.add(notification)

    if new_achievements:
        db.commit()
        for item in new_achievements:
            db.refresh(item)

    return new_achievements


@router.get("/stats", response_model=UserStatsResponse, summary="获取成就统计")
def get_achievement_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return UserStatsResponse(**get_user_stats(current_user.id, db))


@router.get("/list", summary="获取已解锁成就")
def get_unlocked_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).order_by(UserAchievement.unlocked_at.desc()).all()

    return {
        "unlocked": [
            {
                "id": item.id,
                "achievement_id": item.achievement_id,
                "achievement_name": item.achievement_name,
                "achievement_desc": item.achievement_desc,
                "category": item.category,
                "tier": item.tier,
                "icon": item.icon,
                "unlocked_at": item.unlocked_at.isoformat() if item.unlocked_at else None
            }
            for item in achievements
        ],
        "total_count": len(achievements),
        "total_achievements": len(ACHIEVEMENTS)
    }


@router.get("/all", summary="获取所有成就")
def get_all_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    unlocked_ids = set(
        row[0]
        for row in db.query(UserAchievement.achievement_id).filter(
            UserAchievement.user_id == current_user.id
        ).all()
    )

    stats = get_user_stats(current_user.id, db)

    achievements = []

    for achievement_id, achievement in ACHIEVEMENTS.items():
        category = achievement["category"]
        threshold = achievement["threshold"]
        current_value = get_stat_value_by_category(stats, category)

        achievements.append({
            "achievement_id": achievement_id,
            "achievement_name": achievement["name"],
            "achievement_desc": achievement["desc"],
            "category": category,
            "tier": achievement["tier"],
            "icon": achievement["icon"],
            "is_unlocked": achievement_id in unlocked_ids,
            "progress": min(current_value, threshold),
            "threshold": threshold
        })

    return {
        "achievements": achievements,
        "unlocked_count": len(unlocked_ids),
        "total_count": len(ACHIEVEMENTS),
        "stats": stats
    }


@router.post("/check", summary="检查并解锁新成就")
def check_achievements(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_achievements = check_and_unlock_achievements(current_user.id, db)

    total_count = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).count()

    return {
        "unlocked": [
            {
                "id": item.id,
                "achievement_id": item.achievement_id,
                "achievement_name": item.achievement_name,
                "achievement_desc": item.achievement_desc,
                "category": item.category,
                "tier": item.tier,
                "icon": item.icon,
                "unlocked_at": item.unlocked_at.isoformat() if item.unlocked_at else None
            }
            for item in new_achievements
        ],
        "total_count": total_count
    }