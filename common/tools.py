from functools import wraps

from django.core.exceptions import PermissionDenied


def check_user_group(*groups):
    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not request.user.groups.filter(name__in=groups).exists():
                raise PermissionDenied
            return func(request, *args, **kwargs)
        return wrapper
    return decorator