from django.urls import path
from . import views

from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('my-borrows/', views.my_borrows, name='my_borrows'),
    path('return/<int:borrow_id>/', views.return_book, name='return_book'),
]

