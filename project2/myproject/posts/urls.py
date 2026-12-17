from django.urls import path
from . import views

urlpatterns = [
    path('' , views.post_list , name='posts'),
    path('new_post/' , views.new_post , name='new_post'),
    path('<slug:slug>/' , views.post_detail , name='post_detail')

]
