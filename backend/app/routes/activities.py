# 用户活动接口（签到、登录记录、发布记录）
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta, timezone

TZ_CN = timezone(timedelta(hours=8))


def now_cn():
    return datetime.now(TZ_CN).replace(tzinfo=None)


from app.database import get_db
from app.models.user import User, UserActivity
from app.schemas.activity import ActivityCheckinResponse, ActivityStatsResponse, ActivityDayData
from app.dependencies import get_current_user
from app.routes.achievements import check_and_unlock_achievements

router = APIRouter(prefix="/api/activities", tags=["用户活动"])


@router.post("/checkin", response_model=ActivityCheckinResponse, summary="每日签到")
def daily_checkin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = now_cn().strftime("%Y-%m-%d")

    existing = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_type == "checkin",
        UserActivity.activity_date == today
    ).first()

    if existing:
        total_days = db.query(UserActivity).filter(
            UserActivity.user_id == current_user.id,
            UserActivity.activity_type == "checkin"
        ).count()

        return ActivityCheckinResponse(
            message="今日已签到",
            today_checked=True,
            total_days=total_days
        )

    new_activity = UserActivity(
        user_id=current_user.id,
        activity_type="checkin",
        activity_date=today,
        count=1
    )

    db.add(new_activity)
    db.commit()

    total_days = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_type == "checkin"
    ).count()

    return ActivityCheckinResponse(
        message="签到成功！",
        today_checked=False,
        total_days=total_days
    )


@router.get("/checkin-status", response_model=ActivityCheckinResponse, summary="查询今日签到状态")
def get_checkin_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = now_cn().strftime("%Y-%m-%d")

    existing = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_type == "checkin",
        UserActivity.activity_date == today
    ).first()

    total_days = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_type == "checkin"
    ).count()

    return ActivityCheckinResponse(
        message="已签到" if existing else "未签到",
        today_checked=existing is not None,
        total_days=total_days
    )


@router.post("/record-login", summary="记录登录")
def record_login(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    today = now_cn().strftime("%Y-%m-%d")

    existing = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_type == "login",
        UserActivity.activity_date == today
    ).first()

    if existing:
        existing.count += 1
    else:
        new_activity = UserActivity(
            user_id=current_user.id,
            activity_type="login",
            activity_date=today,
            count=1
        )
        db.add(new_activity)

    db.commit()

    # 登录后检查登录天数成就
    new_achievements = check_and_unlock_achievements(current_user.id, db)

    return {
        "message": "登录记录已更新",
        "new_achievements": [
            {
                "achievement_id": item.achievement_id,
                "achievement_name": item.achievement_name,
                "achievement_desc": item.achievement_desc,
                "category": item.category,
                "tier": item.tier,
                "icon": item.icon
            }
            for item in new_achievements
        ]
    }


@router.get("/stats", response_model=ActivityStatsResponse, summary="获取活动统计（日历数据）")
def get_activity_stats(
    days: int = 365,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    end_date = now_cn()
    start_date = end_date - timedelta(days=days)

    activities = db.query(UserActivity).filter(
        UserActivity.user_id == current_user.id,
        UserActivity.activity_date >= start_date.strftime("%Y-%m-%d")
    ).all()

    # 构建日期数据字典
    date_data = {}

    for act in activities:
        if act.activity_date not in date_data:
            date_data[act.activity_date] = {
                "checkin": 0,
                "login": 0,
                "publish": 0
            }

        if act.activity_type in date_data[act.activity_date]:
            date_data[act.activity_date][act.activity_type] += act.count

    # 生成完整的日期列表
    day_list = []
    current = start_date

    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        data = date_data.get(date_str, {
            "checkin": 0,
            "login": 0,
            "publish": 0
        })

        day_list.append(ActivityDayData(
            date=date_str,
            checkin=data["checkin"],
            login=data["login"],
            publish=data["publish"],
            total=data["checkin"] + data["login"] + data["publish"]
        ))

        current += timedelta(days=1)

    # 计算连续签到天数
    streak = 0
    check_date = now_cn()

    while True:
        date_str = check_date.strftime("%Y-%m-%d")

        exists = db.query(UserActivity).filter(
            UserActivity.user_id == current_user.id,
            UserActivity.activity_type == "checkin",
            UserActivity.activity_date == date_str
        ).first()

        if exists:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    # 统计总数
    total_checkins = sum(d.checkin for d in day_list)
    total_logins = sum(d.login for d in day_list)
    total_publishes = sum(d.publish for d in day_list)

    return ActivityStatsResponse(
        total_checkins=total_checkins,
        total_logins=total_logins,
        total_publishes=total_publishes,
        streak_days=streak,
        days=day_list
    )


@router.get("/public-stats/{user_id}", response_model=ActivityStatsResponse, summary="获取用户公开活动统计")
def get_public_stats(
    user_id: int,
    days: int = 365,
    db: Session = Depends(get_db)
):
    end_date = now_cn()
    start_date = end_date - timedelta(days=days)

    activities = db.query(UserActivity).filter(
        UserActivity.user_id == user_id,
        UserActivity.activity_date >= start_date.strftime("%Y-%m-%d")
    ).all()

    date_data = {}

    for act in activities:
        if act.activity_date not in date_data:
            date_data[act.activity_date] = {
                "checkin": 0,
                "login": 0,
                "publish": 0
            }

        if act.activity_type in date_data[act.activity_date]:
            date_data[act.activity_date][act.activity_type] += act.count

    day_list = []
    current = start_date

    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        data = date_data.get(date_str, {
            "checkin": 0,
            "login": 0,
            "publish": 0
        })

        day_list.append(ActivityDayData(
            date=date_str,
            checkin=data["checkin"],
            login=data["login"],
            publish=data["publish"],
            total=data["checkin"] + data["login"] + data["publish"]
        ))

        current += timedelta(days=1)

    streak = 0
    check_date = now_cn()

    while True:
        date_str = check_date.strftime("%Y-%m-%d")

        exists = db.query(UserActivity).filter(
            UserActivity.user_id == user_id,
            UserActivity.activity_type == "checkin",
            UserActivity.activity_date == date_str
        ).first()

        if exists:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    return ActivityStatsResponse(
        total_checkins=sum(d.checkin for d in day_list),
        total_logins=sum(d.login for d in day_list),
        total_publishes=sum(d.publish for d in day_list),
        streak_days=streak,
        days=day_list
    )