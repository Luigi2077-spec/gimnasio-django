from functools import wraps

from django.conf import settings
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.views import redirect_to_login


def valid_session_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        user = request.user
        session_user_id = request.session.get("_auth_user_id")
        if not user.is_authenticated or session_user_id != str(user.pk):
            return redirect_to_login(
                request.get_full_path(),
                settings.LOGIN_URL,
                REDIRECT_FIELD_NAME,
            )
        return view_func(request, *args, **kwargs)

    return wrapped_view
