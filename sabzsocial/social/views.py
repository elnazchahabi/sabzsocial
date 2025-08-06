# social/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import logout
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count
from django.contrib import messages
from taggit.models import Tag

# Import کردن فرم‌ها و مدل‌ها به صورت صریح
from .forms import (
    UserRegisterForm, UserEditForm, TicketForm, PostForm, CommentForm
)
from .models import User, Post, Contact

# ===================================================================
# Views مربوط به احراز هویت و پروفایل
# ===================================================================

def register(request):
    """کاربر جدید را ثبت‌نام می‌کند."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, "ثبت‌نام شما با موفقیت انجام شد. اکنون می‌توانید وارد شوید.")
            return redirect('social:login')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

def log_out(request):
    """کاربر را از سیستم خارج کرده و به صفحه لاگین هدایت می‌کند."""
    logout(request)
    messages.info(request, "شما با موفقیت از حساب کاربری خود خارج شدید.")
    return redirect("social:login")


@login_required
def profile(request):
    """ویوی بهینه‌شده برای نمایش صفحه پروفایل کاربر."""
    user = User.objects.prefetch_related(
        'user_posts__images', 
        'followers', 
        'following', 
        'saved_posts__images'
    ).get(id=request.user.id)

    my_posts = user.user_posts.all()
    
    context = {
        'user': user,
        'my_posts': my_posts,
        'saved_posts': user.saved_posts.all(),
        'followers': user.followers.all()[:5],
        'following': user.following.all()[:5],
        'post_count': my_posts.count(),
        'followers_count': user.followers.count(),
        'following_count': user.following.count(),
    }
    return render(request, 'social/profile.html', context)


@login_required
def edit_user(request):
    """ویرایش اطلاعات کاربر."""
    if request.method == 'POST':
        user_form = UserEditForm(request.POST, instance=request.user, files=request.FILES)
        if user_form.is_valid():
            user_form.save()
            messages.success(request, "پروفایل شما با موفقیت به‌روزرسانی شد.")
            return redirect('social:profile')
    else:
        user_form = UserEditForm(instance=request.user)
    
    return render(request, 'registration/edit_user.html', {'user_form': user_form})


def ticket(request):
    """ارسال تیکت به پشتیبانی."""
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            message = f"نام: {cd['name']}\nایمیل: {cd['email']}\nتلفن: {cd['phone']}\n\nپیام:\n{cd['message']}"
            send_mail(
                subject=cd['subject'],
                message=message,
                from_email='your-email@example.com',
                recipient_list=['admin-email@example.com'],
                fail_silently=False
            )
            messages.success(request, 'پیام شما به پشتبانی ارسال شد. سپاسگزاریم!')
            return redirect('social:ticket')
    else:
        form = TicketForm()
    return render(request, "forms/ticket.html", {'form': form})

# ===================================================================
# Views مربوط به پست‌ها
# ===================================================================

def post_list(request, tag_slug=None):
    """لیست تمام پست‌ها را نمایش می‌دهد یا بر اساس تگ فیلتر می‌کند."""
    posts = Post.objects.select_related('author').prefetch_related('tags', 'likes').all()
    tag = None

    if tag_slug:
        tag = get_object_or_404(Tag, slug=tag_slug)
        posts = posts.filter(tags__in=[tag])

    latest_users = User.objects.filter(is_active=True).order_by('-date_joined').distinct()[:2]
    
    paginator = Paginator(posts, 3)
    page = request.GET.get('page')
    try:
        posts_page = paginator.page(page)
    except PageNotAnInteger:
        posts_page = paginator.page(1)
    except EmptyPage:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return HttpResponse('')
        posts_page = paginator.page(paginator.num_pages)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'social/list_ajax.html', {'posts': posts_page})

    return render(request, "social/list.html", {
        'posts': posts_page,
        'tag': tag,
        'latest_users': latest_users,
    })


@login_required
def create_post(request):
    """ایجاد یک پست جدید."""
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m()
            messages.success(request, "پست شما با موفقیت ایجاد شد.")
            return redirect(post.get_absolute_url())
    else:
        form = PostForm()
    return render(request, 'forms/create-post.html', {'form': form})


def post_detail(request, pk):
    """جزئیات یک پست را نمایش می‌دهد."""
    post = get_object_or_404(Post.objects.select_related('author'), id=pk)
    
    post_tags_ids = post.tags.values_list('id', flat=True)
    similar_posts = Post.objects.filter(tags__in=post_tags_ids)\
                                .exclude(id=post.id)\
                                .annotate(same_tags=Count('tags'))\
                                .order_by('-same_tags', '-created')[:4]
    
    comment_form = CommentForm()

    context = {
        'post': post,
        'similar_posts': similar_posts,
        'form': comment_form
    }
    return render(request, "social/detail.html", context)


@login_required
@require_POST
def post_comment(request, post_id):
    """یک کامنت برای پست ثبت می‌کند."""
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.name = request.user.get_full_name() or request.user.username
        comment.save()
        messages.success(request, "نظر شما با موفقیت ثبت شد.")
    return redirect(post.get_absolute_url())

# ===================================================================
# Views مربوط به کاربران و روابط
# ===================================================================

@login_required
def user_list(request):
    """لیست تمام کاربران فعال را نمایش می‌دهد."""
    users = User.objects.filter(is_active=True).exclude(id=request.user.id)
    return render(request, 'user/user_list.html', {'users': users})


@login_required
def user_detail(request, username):
    """جزئیات پروفایل یک کاربر دیگر را نمایش می‌دهد."""
    user = get_object_or_404(User, username=username, is_active=True)
    return render(request, 'user/user_detail.html', {'user': user})


@login_required
def contact(request, username, rel):
    """لیست فالوئرها یا فالووینگ‌های یک کاربر را نمایش می‌دهد."""
    user = get_object_or_404(User, username=username)
    if rel == 'following':
        users = user.following.all()
    elif rel == 'followers':
        users = user.followers.all()
    else:
        users = []
        
    return render(request, 'user/user_list.html', {'users': users, 'profile_user': user})

# ===================================================================
# Views مربوط به AJAX (لایک، ذخیره، فالو)
# ===================================================================

@login_required
@require_POST
def like_post(request):
    """یک پست را لایک یا آنلایک می‌کند."""
    post_id = request.POST.get('post_id')
    post = get_object_or_404(Post, id=post_id)
    
    if post.likes.filter(id=request.user.id).exists():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True
        
    return JsonResponse({'liked': liked, 'likes_count': post.total_likes})


@login_required
@require_POST
def save_post(request):
    """یک پست را ذخیره یا از حالت ذخیره خارج می‌کند."""
    post_id = request.POST.get('post_id')
    post = get_object_or_404(Post, id=post_id)

    if post.saved_by.filter(id=request.user.id).exists():
        post.saved_by.remove(request.user)
        saved = False
    else:
        post.saved_by.add(request.user)
        saved = True
        
    return JsonResponse({'saved': saved})


@login_required
@require_POST
def user_follow(request):
    """یک کاربر را فالو یا آنفالو می‌کند."""
    user_id = request.POST.get('id')
    action = request.POST.get('action')
    if user_id and action:
        try:
            user_to_follow = User.objects.get(id=user_id)
            if action == 'follow':
                Contact.objects.get_or_create(user_from=request.user, user_to=user_to_follow)
            else:
                Contact.objects.filter(user_from=request.user, user_to=user_to_follow).delete()
            
            return JsonResponse({'status': 'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'کاربر یافت نشد.'})
    return JsonResponse({'status': 'error', 'message': 'درخواست نامعتبر است.'})