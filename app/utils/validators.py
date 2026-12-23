import re
from flask import request
from app.utils.responses import success

def clean_text(value, field, minimum=1, maximum=5000, required=True):
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be text")
    value = value.strip()
    if required and len(value) < minimum:
        raise ValueError(f"{field} is required")
    if len(value) > maximum:
        raise ValueError(f"{field} is too long")
    return value

def valid_email(value):
    value = clean_text(value, "Email", 3, 254).lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        raise ValueError("Enter a valid email address")
    return value

def paginate(query, serializer, max_per_page=100):
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(max_per_page, max(1, int(request.args.get("per_page", 20))))
    except (ValueError, TypeError):
        page, per_page = 1, 20
    items = query.paginate(page=page, per_page=per_page, error_out=False)
    return success({"items": [serializer(x) for x in items.items], "pagination": {
        "page": items.page, "per_page": items.per_page, "total": items.total, "pages": items.pages}})
