import random
import string

# from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect,reverse
from django.views.decorators.http import require_http_methods

from bauth.forms import RegisterForm, LoginForm
from bauth.models import CaptchaModel,UserProfile
from django.contrib.auth import get_user_model,login,logout
User = get_user_model()
# Create your views here.
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from blog.models import Blog

@require_http_methods(['GET','POST'])
def blogin(request):
    if request.method == 'GET':
        return render(request,'login.html')
    else:
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            remember = form.cleaned_data.get('remember')
            user = User.objects.filter(email=email).first() ## 去表中把这个邮箱的数据查找出来
            if user and user.check_password(password):
                ## 登录
                login(request,user)
                # user.is_authenticated = True
                ## 判断是否需要记住我
                if not remember: ## 如果没有点击记住我，那么就要设置过期时间为0，即浏览器关闭后就会过期
                    request.session.set_expiry(0)
                ## 没有点击的话（需要记住，2周过期），什么都不做，默认2周的过期时间
                return redirect("/")
        else:
            print('邮箱或者密码错误')
            # form.add_error('email','邮箱或者密码错误！')
            # return render(request,'login.html',context={'form':form})
            return render(request,'login.html')

    return render(request,'login.html')

def bloginout(request):
    logout(request)
    return redirect("/")
@require_http_methods(['GET','POST'])
def register(request):
    if request.method == 'GET':
        return render(request,'register.html')
    else:
        form = RegisterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            User.objects.create_user(username=username,email=email,password=password) ## 存储起来
            return redirect(reverse('bauth:login'))
        else:
            print(form.errors)
            return redirect(reverse('bauth:register')) ## 重新跳转到注册页面
            # return render(request,'register.html',context={'form':form})

        pass

def send_email_captcha(request):
    email = request.GET.get('email')
    if not email:
        return JsonResponse({"code":400,"message":'必须传递邮箱'})
    captcha = ''.join(random.sample(string.digits,4))
    # 存储到数据库中
    CaptchaModel.objects.update_or_create(email=email,defaults={"captcha":captcha})
    print(captcha)
    send_mail(
        subject='御膳房',
        message=f'验证码是：{captcha}',
        from_email= None,
        recipient_list=[email])
    return JsonResponse({"code":200,"message":'邮箱验证码发送成功'})

## 个人中心
@login_required(login_url='/auth/login/')
def profile(request):
    user = request.user
    blogs = Blog.objects.filter(author=user).order_by('-pub_time')

    paginator = Paginator(blogs, 6)
    page = request.GET.get('page')

    try:
        blog_list = paginator.page(page)
    except PageNotAnInteger:
        blog_list = paginator.page(1)
    except EmptyPage:
        blog_list = paginator.page(paginator.num_pages)

    total_blogs = blogs.count()
    total_comments = sum(blog.comments.count() for blog in blogs)

    return render(request, 'profile.html', {
        'user': user,
        'blogs': blog_list,
        'total_blogs': total_blogs,
        'total_comments': total_comments,
    })

## 个人信息修改
@login_required(login_url='/auth/login/')
@require_http_methods(['GET', 'POST'])
def edit_profile(request):
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)

    if request.method == 'GET':
        return render(request, 'edit_profile.html', {
            'user': user,
            'profile': profile
        })
    else:
        username = request.POST.get('username')
        email = request.POST.get('email')

        if username:
            user.username = username
        if email:
            user.email = email

        if 'avatar' in request.FILES:
            profile.avatar = request.FILES.get('avatar')

        user.save()
        profile.save()

        return redirect(reverse('bauth:profile'))