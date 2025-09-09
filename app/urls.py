from django.urls import path
from .views import (
    commit_list_create, commit_update_delete,
    movie_list, actor_list,
    RequestOTPView, VerifyOTPView
)

urlpatterns = [
    path('auth/request-otp/', RequestOTPView.as_view(), name='request-otp'),
    path('auth/verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('commits/', commit_list_create, name='commit-list-create'),
    path('commits/<int:pk>/', commit_update_delete, name='commit-update-delete'),
    path('movies/', movie_list, name='movie-list'),
    path('actors/', actor_list, name='actor-list'),
]
