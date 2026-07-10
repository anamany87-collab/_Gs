from django.apps import AppConfig


class UsersignupConfig(AppConfig):
    name = 'usersignup'

    def ready(self):
        import usersignup.signals