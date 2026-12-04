from fastapi import HTTPException


def ensure(condition, message, status=409):
    if not condition:
        raise HTTPException(status, message)


def version(entity, expected):
    ensure(
        entity.version == expected,
        "Dữ liệu đã thay đổi. Tải lại và kiểm tra trước khi gửi tiếp.",
    )


TRANSITIONS = {
    "SENT": {"PREPARING", "UNAVAILABLE"},
    "PREPARING": {"READY", "UNAVAILABLE"},
}


def next_item(current, target):
    ensure(
        target in TRANSITIONS.get(current, set()),
        "Không thể chuyển món sang trạng thái này.",
    )
