from app.config import get_settings


def is_admin(user_id: int) -> bool:
    return user_id in get_settings().admin_id_list
