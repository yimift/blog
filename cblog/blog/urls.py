
from django.contrib import admin
from django.urls import path

from blog import views

app_name = "blog"
urlpatterns = [
    path("",views.index,name="index" ),
    path('blog/detail/<blog_id>/',views.blog_detail,name="blog_detail" ),
    path('blog/pub',views.pub_blog,name="pub_blog" ),
    path('blog/comment/pub',views.pub_comment,name="pub_comment" ),
    path('search',views.search,name="search" ),
    path('blog/ai/generate', views.ai_generate_blog, name='ai_generate_blog'),
    path('blog/ai/chat', views.ai_chat, name='ai_chat'),
    path('blog/ai/clear', views.ai_clear_chat, name='ai_clear_chat'),
    path('blog/upload/image', views.upload_image, name='upload_image'),
    path('blog/delete/<int:blog_id>/',views.delete_blog,name="delete_blog" ),
]

