from calendar import monthrange
from datetime import date, timedelta


def calculate(rule, events, calendar):
    kind = rule.get("kind")
    if kind == "fixed":
        days = [date.fromisoformat(rule["date"])] if rule.get("date") else []
        reason = "원문에 명시된 고정일"
    elif kind == "relative":
        event = rule.get("event")
        if event not in events:
            return [], "기준 사건 미등록"
        count = rule.get("days")
        if (type(count) is not int or not 1 <= count <= 366
                or type(rule.get("inclusive")) is not bool
                or rule.get("unit") not in ("calendar", "business")
                or rule.get("adjust") not in ("none", "next", "previous")):
            return [], "일수·초일·휴일 조정 정책 확인 필요"
        anchor = date.fromisoformat(events[event])
        holidays = {date.fromisoformat(day) for day in calendar["holidays"]}
        def working(day):
            return day.weekday() not in calendar["weekend"] and day not in holidays
        day = anchor if rule["inclusive"] else anchor + timedelta(days=1)
        remaining = count
        while True:
            if rule["unit"] == "calendar" or working(day):
                remaining -= 1
                if remaining == 0:
                    break
            day += timedelta(days=1)
        adjustment = rule["adjust"]
        if adjustment != "none":
            while not working(day):
                day += timedelta(days=1 if adjustment == "next" else -1)
        days = [day]
        inclusion = "초일 포함" if rule["inclusive"] else "초일 제외"
        reason = f"{event} {anchor} · {count}일 · {rule['unit']} · {inclusion} · 휴일 조정 {adjustment}"
    elif kind == "monthly":
        start = rule.get("start")
        count = rule.get("count")
        if (not start or type(count) is not int or not 1 <= count <= 60
                or rule.get("short_month") not in ("last", "skip")):
            return [], "반복 시작일·횟수·짧은 달 정책 확인 필요"
        anchor = date.fromisoformat(start)
        days = []
        for index in range(count):
            year, month = divmod(anchor.year * 12 + anchor.month - 1 + index, 12)
            last = monthrange(year, month + 1)[1]
            if anchor.day <= last or rule["short_month"] == "last":
                days.append(date(year, month + 1, min(last, anchor.day)))
        reason = f"{anchor}부터 {count}개월 · 짧은 달 정책 {rule['short_month']}"
    else:
        return [], "해석 검토 필요"
    return [day.isoformat() for day in days], reason if days else "기한 미정"

