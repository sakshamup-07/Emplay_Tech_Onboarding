from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.api_login, name="api_login"),
    path('orders/', views.orders_view, name='orders'),
    path('orders/<int:order_id>/', views.order_detail_view, name='order_detail'),
]
