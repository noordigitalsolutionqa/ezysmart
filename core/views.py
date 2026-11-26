from django.shortcuts import render

from .premium import premium_home_data


def home(request):
    return render(request, 'core/home.html', premium_home_data(request))
