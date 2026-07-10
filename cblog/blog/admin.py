from django.contrib import admin

from blog import models


# Register your models here.
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

class BlogAdmin(admin.ModelAdmin):
    list_display = ['title','content','pub_time','category','author']

class BlogCommentAdmin(admin.ModelAdmin):
    list_display = ['content','pub_time','author','blog']

admin.site.register(models.BlogCategory, BlogCategoryAdmin)
admin.site.register(models.Blog, BlogAdmin)
admin.site.register(models.BlogComment, BlogCommentAdmin)