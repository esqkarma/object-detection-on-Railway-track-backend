from django.db import models
from django.contrib.auth.models import User


class Railway_police(models.Model):
    place = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    mail = models.CharField(max_length=200)
    incharge = models.CharField(max_length=100)

    LOGIN = models.OneToOneField(User,on_delete=models.CASCADE)


class Authority(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    station_name = models.CharField(max_length=100)
    email = models.CharField(max_length=100)
    LOGIN = models.OneToOneField(User, on_delete=models.CASCADE)

class Complaint(models.Model):
    complaint = models.CharField(max_length=1000)
    reply = models.CharField(max_length=1000)
    date_time=models.DateTimeField()
    AUTHORITY = models.ForeignKey(Authority,on_delete=models.CASCADE)


class Criminal(models.Model):
    name = models.CharField(max_length=100)
    place = models.CharField(max_length=100)
    image = models.ImageField()


class Alerts(models.Model):
    message = models.CharField(max_length=100)
    type = models.CharField(max_length=1000)
    image = models.ImageField()
    date_time = models.DateTimeField()
    CRIMINAL = models.ForeignKey(Criminal,on_delete=models.CASCADE)
