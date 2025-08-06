# social/signals.py

from django.db.models.signals import m2m_changed, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Post

# نکته مهم: بهتر است وظایف زمان‌بر مانند ارسال ایمیل به صورت غیرهمزمان (Asynchronous)
# و با ابزارهایی مانند Celery یا Django-Q انجام شود تا سرعت پاسخ به کاربر کاهش نیابد.
# در اینجا کد به صورت ساده نوشته شده است.

@receiver(m2m_changed, sender=Post.likes.through)
def update_post_likes_count(sender, instance, **kwargs):
    """
    هر زمان که لایک‌های یک پست تغییر کرد، تعداد کل لایک‌ها را در فیلد total_likes به‌روز می‌کند.
    """
    instance.total_likes = instance.likes.count()
    instance.save()


@receiver(m2m_changed, sender=Post.saved_by.through)
def update_post_saves_count(sender, instance, **kwargs):
    """
    هر زمان که ذخیره‌های یک پست تغییر کرد، تعداد کل را در فیلد total_saves به‌روز می‌کند.
    """
    instance.total_saves = instance.saved_by.count()
    instance.save()


@receiver(post_delete, sender=Post)
def notify_author_on_post_delete(sender, instance, **kwargs):
    """
    پس از حذف یک پست، یک ایمیل اطلاع‌رسانی به نویسنده آن ارسال می‌کند.
    """
    # اطمینان از اینکه نویسنده و ایمیل او وجود دارند
    if instance.author and instance.author.email:
        author = instance.author
        subject = f"پست شما با عنوان '{instance.title}' حذف شد"
        message = f"سلام {author.username},\n\nپست شما با شناسه {instance.id} از سیستم حذف گردید."
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL, # ایمیل فرستنده از تنظیمات خوانده شود
            [author.email],
            fail_silently=False # اگر ارسال ایمیل مهم است، این گزینه باید False باشد
        )