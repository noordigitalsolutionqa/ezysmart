from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path(
        'write/<slug:slug>/',
        views.submit_review,
        name='submit'
    ),
    path(
        'helpful/<int:pk>/',
        views.helpful_vote,
        name='helpful'
    ),
    path(
        'question/<slug:slug>/',
        views.ask_question,
        name='question'
    ),
]
