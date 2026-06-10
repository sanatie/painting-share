# 用户活动 Schema
from pydantic import BaseModel


class ActivityCheckinResponse(BaseModel):
    message: str
    today_checked: bool
    total_days: int

    class Config:
        title = "签到响应"
        orm_mode = True


class ActivityDayData(BaseModel):
    date: str
    checkin: int = 0
    login: int = 0
    publish: int = 0
    total: int = 0

    class Config:
        title = "日活动数据"
        orm_mode = True


class ActivityStatsResponse(BaseModel):
    total_checkins: int = 0
    total_logins: int = 0
    total_publishes: int = 0
    streak_days: int = 0
    days: list[ActivityDayData] = []

    class Config:
        title = "活动统计响应"
        orm_mode = True
