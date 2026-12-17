from django.db import models
from django.conf import settings

class Notes(models.Model):
    NOTES_CHOICE =[
        "done" ,"Done",
        "pending","Pending",
        "incomplete","Incomplete"
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )