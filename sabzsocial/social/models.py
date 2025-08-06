# social/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.urls import reverse
from taggit.managers import TaggableManager
from django.conf import settings # برای استفاده از User مدل پیش‌فرض پروژه

# User مدل بهتر است از settings.AUTH_USER_MODEL گرفته شود
# اما برای سادگی، فعلاً از User مستقیم استفاده می‌کنیم.

# models.py

# social/models.py

class User(AbstractUser):
    # فیلدهای زیر در کد شما جا افتاده بودند
    date_of_birth = models.DateField(blank=True, null=True, verbose_name="تاریخ تولد")
    bio = models.TextField(null=True, blank=True, verbose_name="درباره")
    photo = models.ImageField(upload_to="account_images/", blank=True, null=True, verbose_name="عکس پروفایل")
    job = models.CharField(max_length=250, null=True, blank=True, verbose_name="شغل")

    # این فیلد وجود داشت اما برای کامل بودن اینجا هم آورده شده
    phone = models.CharField(
        max_length=11, 
        unique=True, 
        null=True, 
        blank=True,
        error_messages={
            'unique': "این شماره تلفن قبلاً در سیستم ثبت شده است.",
        }
    )
    following = models.ManyToManyField(
        'self', 
        through='Contact', 
        related_name="followers", 
        symmetrical=False
    )

    def get_absolute_url(self):
        return reverse('social:user_detail', args=[self.username])
    

    
class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_posts", verbose_name="نویسنده")
    description = models.TextField(verbose_name="توضیحات")
    title = models.CharField(max_length=250, verbose_name="عنوان")
    published = models.BooleanField(default=False, verbose_name="منتشر شده")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="liked_posts", blank=True)
    saved_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='saved_posts', blank=True)
    total_likes = models.PositiveIntegerField(db_index=True, default=0) # ایندکس برای فیلدهای شمارشی مفید است
    total_saves = models.PositiveIntegerField(db_index=True, default=0) # ایندکس برای فیلدهای شمارشی مفید است
    active = models.BooleanField(default=True)
    tags = TaggableManager()

    class Meta:
        ordering = ['-created']
        indexes = [
            models.Index(fields=['-created']),
            # ایندکس‌ها قبلاً روی فیلدهای total_likes/saves تعریف شده‌اند.
        ]
        verbose_name = "پست"
        verbose_name_plural = "پست ها"

    def __str__(self):
        # نمایش خواناتر و امن‌تر
        author_name = self.author.get_full_name() or self.author.username
        return f"پست از {author_name}: {self.title}"

    def get_absolute_url(self):
        return reverse('social:post_detail', args=[self.id])

    def delete(self, *args, **kwargs):
        # حذف فایل‌های فیزیکی عکس‌ها از سرور هنگام حذف پست
        for img in self.images.all():
            img.delete() # متد delete خود مدل Image فراخوانی می‌شود
        super().delete(*args, **kwargs)


class Contact(models.Model):
    user_from = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='rel_from_set', on_delete=models.CASCADE)
    user_to = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='rel_to_set', on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            # ایندکس قبلاً روی created تعریف شده
        ]
        ordering = ('-created',)
        # برای جلوگیری از فالو کردن تکراری یک کاربر
        unique_together = ('user_from', 'user_to')

    def __str__(self):
        return f"{self.user_from} follows {self.user_to}"


class Image(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="images", verbose_name="پست")
    image_file = models.ImageField(upload_to="post_images/")
    title = models.CharField(max_length=250, verbose_name="عنوان", null=True, blank=True)
    description = models.TextField(verbose_name="توضیحات", null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        verbose_name = "تصویر"
        verbose_name_plural = "تصویر ها"

    def delete(self, *args, **kwargs):
        # حذف فایل فیزیکی از سرور
        if self.image_file:
            self.image_file.delete(save=False) # save=False برای جلوگیری از ذخیره مجدد مدل
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.title or f"Image for post {self.post.id}"


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments", verbose_name="پست")
    name = models.CharField(max_length=250,null=True,blank=True, verbose_name="نام")
    body = models.TextField(verbose_name="متن کامنت")
    created = models.DateTimeField(auto_now_add=True, db_index=True)
    updated = models.DateTimeField(auto_now=True)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ['created']
        indexes = [
            models.Index(fields=['created'])
        ]
        verbose_name = "کامنت"
        verbose_name_plural = "کامنت ها"

    def __str__(self):
        return f"Comment by {self.name} on {self.post.title}"