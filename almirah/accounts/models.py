from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user, created before the first migration so it can grow later.

    Email is unique because it will be used for password reset.
    """

    email = models.EmailField("email address", unique=True)
