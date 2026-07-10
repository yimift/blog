import json

from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from blog.ai_service import generate_blog_content

# Create your views here
from django.http import HttpResponse, JsonResponse
from django.urls import reverse_lazy, reverse
from django.views.decorators.http import require_http_methods, require_POST, require_GET
from django.shortcuts import render, redirect, reverse

from blog.forms import PubBlogForm
from blog.models import BlogCategory, Blog, BlogComment
from django.conf import settings
from blog.ai_service import generate_blog_content, get_client

from datetime import datetime
from django.conf import settings
import os
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


def index(request):
    category_id = request.GET.get('category')
    categories = BlogCategory.objects.all()

    blogs = Blog.objects.all()
    if category_id:
        blogs = blogs.filter(category_id=category_id)

    paginator = Paginator(blogs, 6)
    page = request.GET.get('page')

    try:
        blogs = paginator.page(page)
    except PageNotAnInteger:
        blogs = paginator.page(1)
    except EmptyPage:
        blogs = paginator.page(paginator.num_pages)

    return render(request, "index.html", context={
        'blogs': blogs,
        'categories': categories,
        'selected_category': category_id
    })


def blog_detail(request,blog_id):
    try:
        blog=Blog.objects.get(pk=blog_id)
    except Exception as e:
        blog = None
    return render(request,"blog_detail.html",context={'blog':blog})

    return render(request,"blog_detail.html")
def blog_list(request):
    return render(request,"blog_list.html")


## 后端实现
# @login_required(login_url=reverse_lazy("bauth:login"))
@login_required(login_url="/auth/login/")
@require_http_methods(['GET','POST'])
def pub_blog(request):
    if request.method == 'GET':
        categories = BlogCategory.objects.all()
        return render(request,"pub_blog.html",context={'categories':categories})
    else:
        print("POST数据：", request.POST)
        print("FILES数据：", request.FILES)
        form = PubBlogForm(request.POST, request.FILES)
        if form.is_valid():
            title = form.cleaned_data.get('title')
            content = form.cleaned_data.get('content')
            category_id = form.cleaned_data.get('category')
            cover_image = request.FILES.get('cover_image')
            print("封面图片：", cover_image)
            blog=Blog.objects.create(title=title,content=content,category_id=category_id,author=request.user, cover_image=cover_image)
            print("保存后的封面：", blog.cover_image)

            return redirect('/blog/detail/' + str(blog.id))
        else:
            print(form.errors)
            categories = BlogCategory.objects.all()
            return render(request, "pub_blog.html", context={
                'categories': categories,
                'errors': form.errors
            })
@require_POST
@login_required()
def pub_comment(request):
    blog_id = request.POST.get('blog_id')
    content = request.POST.get('content')
    BlogComment.objects.create(content=content, blog_id=blog_id, author=request.user)
    # 重新加载博客详情页
    return redirect(reverse("blog:blog_detail", kwargs={'blog_id': blog_id}))

@require_GET
def search(request):
    # /search?q=xxx
    q = request.GET.get('q')
    # 从博客的标题和内容中查找含有q关键字的博客
    blogs = Blog.objects.filter(Q(title__icontains=q)|Q(content__icontains=q)).all()
    return render(request, 'index.html', context={"blogs": blogs})


## 删除博客
@login_required(login_url="/auth/login/")
@require_POST
def delete_blog(request, blog_id):
    try:
        blog = Blog.objects.get(pk=blog_id)
        if blog.author == request.user:
            blog.delete()
            return JsonResponse({'code': 200, 'message': '删除成功'})
        else:
            return JsonResponse({'code': 403, 'message': '无权限删除'})
    except Blog.DoesNotExist:
        return JsonResponse({'code': 404, 'message': '博客不存在'})

@login_required(login_url="/auth/login/")
@require_POST
def ai_generate_blog(request):
    try:
        data = json.loads(request.body)
        title = data.get('title', '').strip()
        keywords = data.get('keywords', '').strip()
        if not title:
            return JsonResponse({'code': 400, 'message': '请先填写标题'})
        content = generate_blog_content(title, keywords)
        return JsonResponse({'code': 200, 'message': '生成成功', 'data': {'content': content}})
    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'message': '请求格式错误'})
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'AI 生成失败：{e}'})




### ai功能实现
@login_required(login_url="/auth/login/")
@require_POST
def ai_chat(request):
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        if not message:
            return JsonResponse({'code': 400, 'message': '请输入消息'})

        chat_history = request.session.get('ai_chat_history', [])

        system_prompt = """你是一个专业的博客写作助手，精通技术文章创作。你的任务是帮助用户完成高质量的博客写作。

可用功能：
1. 文章生成：根据标题和关键词生成完整文章
2. 内容润色：优化已有文章内容，提升可读性
3. 大纲设计：帮助设计文章结构和大纲
4. 标题建议：生成吸引人的标题选项
5. SEO优化：提供SEO优化建议
6. 技术答疑：解答技术问题

请用友好、专业的语气回答，直接给出有用的建议和内容。如果用户要求生成文章，请用HTML格式输出。"""

        messages = [{'role': 'system', 'content': system_prompt}]
        messages.extend(chat_history)
        messages.append({'role': 'user', 'content': message})

        client = get_client()
        response = client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=messages,
            stream=False,
            max_tokens=2000,
        )

        ai_reply = response.choices[0].message.content or ""

        chat_history.append({'role': 'user', 'content': message})
        chat_history.append({'role': 'assistant', 'content': ai_reply})

        if len(chat_history) > 20:
            chat_history = chat_history[-20:]

        request.session['ai_chat_history'] = chat_history

        return JsonResponse({'code': 200, 'message': 'success', 'data': {'reply': ai_reply}})

    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'message': '请求格式错误'})
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'AI 对话失败：{e}'})


@login_required(login_url="/auth/login/")
@require_POST
def ai_clear_chat(request):
    try:
        request.session.pop('ai_chat_history', None)
        return JsonResponse({'code': 200, 'message': '对话已清空'})
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'清空失败：{e}'})

#### 图片上传功能实现

@login_required(login_url="/auth/login/")
@require_POST
def upload_image(request):
    try:
        if 'file' not in request.FILES:
            return JsonResponse({'code': 400, 'message': '请选择要上传的图片'})

        file = request.FILES['file']

        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
        ext = os.path.splitext(file.name)[1].lower()
        if ext not in allowed_extensions:
            return JsonResponse({'code': 400, 'message': '只支持上传图片文件（jpg, jpeg, png, gif, webp）'})

        max_size = 5 * 1024 * 1024
        if file.size > max_size:
            return JsonResponse({'code': 400, 'message': '图片大小不能超过5MB'})

        date_str = datetime.now().strftime('%Y/%m/%d')
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'images', date_str)
        os.makedirs(upload_dir, exist_ok=True)

        filename = f'{datetime.now().strftime("%H%M%S")}_{os.urandom(8).hex()}{ext}'
        file_path = os.path.join(upload_dir, filename)

        with open(file_path, 'wb') as f:
            for chunk in file.chunks():
                f.write(chunk)

        url = f'{settings.MEDIA_URL}images/{date_str}/{filename}'

        return JsonResponse({
            # 'code': 200,
            # 'message': '上传成功',
            'errno': 0,
            'data': {
                'url': url
            }
        })

    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'上传失败：{e}'})
