"""
servicecenter/context_processors.py

Adds role information to the template context so templates can
conditionally show/hide UI elements based on the user's role.
"""


def user_role(request):
    """Add is_admin_user and is_staff_member to the template context."""
    user = request.user
    if user.is_authenticated:
        is_admin = user.is_superuser or user.groups.filter(name='Admin').exists()
        is_staff_member = user.groups.filter(name='Staff').exists()
    else:
        is_admin = False
        is_staff_member = False
    return {
        'is_admin_user': is_admin,
        'is_staff_member': is_staff_member,
    }
