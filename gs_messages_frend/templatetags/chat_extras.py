from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def chat_time(value):
    if not value:
        return ""

    now = timezone.localtime()
    value = timezone.localtime(value)

    today = now.date()
    message_day = value.date()

    if message_day == today:
        # Today -> 14:30
        return value.strftime("%H:%M")

    elif message_day == today - timezone.timedelta(days=1):
        # Yesterday -> Yesterday 14:30
        return f"Yesterday {value.strftime('%H:%M')}"

    elif (today - message_day).days < 7:
        # Within last week -> Monday 14:30
        return value.strftime("%A %H:%M")

    else:
        # Older -> Jul 12
        return value.strftime("%b %d")