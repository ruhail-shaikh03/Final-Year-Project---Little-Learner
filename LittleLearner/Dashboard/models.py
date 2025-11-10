from django.db import models
import Authentication.models as authModels

class Test(models.Model):
    LEVEL_CHOICES = [
        (1, 'Beginner'),
        (2, 'Intermediate'),
        (3, 'Expert'),
    ]
    child = models.ForeignKey(authModels.Child, on_delete=models.CASCADE)
    level = models.PositiveSmallIntegerField(choices=LEVEL_CHOICES, default=1)
    score = models.PositiveSmallIntegerField(default=0)
    date = models.DateTimeField(auto_now_add=True)

class Questions(models.Model):
    LEVEL_CHOICES = [
        (1, 'Beginner'),
        (2, 'Intermediate'),
        (3, 'Expert'),
    ]
    level = models.PositiveSmallIntegerField(choices=LEVEL_CHOICES, default=1)
    question = models.CharField(max_length=50)
    answer = models.CharField(max_length=50)

class TestQuestion(models.Model):
    question = models.ForeignKey(Questions, on_delete=models.CASCADE)
    test = models.ForeignKey(Test, on_delete=models.CASCADE)