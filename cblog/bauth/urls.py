from django.urls import path

from bauth import views

app_name='bauth'
urlpatterns = [
    path('login/',views.blogin,name='login'),
    path('register/',views.register,name='register'),
    path('captcha/',views.send_email_captcha,name='email_captcha'),
    path('logout/',views.bloginout,name='logout'),
    path('profile',views.profile,name='profile'),
    path('profile/edit/',views.edit_profile,name='edit_profile'),
]