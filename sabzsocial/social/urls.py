# social/urls.py

from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views
from .forms import LoginForm

app_name = 'social'

urlpatterns = [
    # URLs مربوط به کاربران و احراز هویت
    path('', views.profile, name='profile'),
    path('login/', auth_views.LoginView.as_view(authentication_form=LoginForm), name="login"),
    path('logout/', views.log_out, name="logout"),
    path('register/', views.register, name="register"),
    path('edit/', views.edit_user, name="edit_account"), # آدرس خواناتر شد
    path('ticket/', views.ticket, name="ticket"),

    # URLs مربوط به تغییر و ریست رمز عبور (با reverse_lazy)
    path('password-change/', auth_views.PasswordChangeView.as_view(
        success_url=reverse_lazy('social:password_change_done')
    ), name="password_change"),
    path('password-change/done/', auth_views.PasswordChangeDoneView.as_view(), name="password_change_done"),
    
    path('password-reset/', auth_views.PasswordResetView.as_view(
        success_url=reverse_lazy('social:password_reset_done')
    ), name="password_reset"),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path('password-reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        success_url=reverse_lazy('social:password_reset_complete')
    ), name="password_reset_confirm"),
    path('password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),

    # URLs مربوط به پست‌ها (یکپارچه شده)
    path('posts/', views.post_list, name="post_list"),
    path('posts/tag/<slug:tag_slug>/', views.post_list, name='post_list_by_tag'), # ادغام شد
    path('posts/create/', views.create_post, name="create_post"), # آدرس خواناتر شد
    path('posts/<int:pk>/', views.post_detail, name="post_detail"), # نوع pk مشخص شد
    path('posts/<int:post_id>/comment/', views.post_comment, name="post_comment"), # نوع post_id مشخص شد
    path('like-post/', views.like_post, name='like_post'), # استاندارد نام‌گذاری
    path('save-post/', views.save_post, name='save_post'),

    # URLs مربوط به لیست کاربران و فالو کردن
    path('users/', views.user_list, name='user_list'),
    path('users/follow/', views.user_follow, name='user_follow'), # به اینجا منتقل شد تا با username اشتباه نشود
    path('users/<str:username>/', views.user_detail, name='user_detail'), # نوع username مشخص شد
    path('users/<str:username>/<str:rel>/', views.contact, name='user_contact'), # نوع متغیرها مشخص شد
]