from django.shortcuts import render
from django.http import HttpResponse


def index(request):
    """
    Главная страница
    """
    return HttpResponse("<h1>Добро пожаловать в новый Django-проект!</h1>")