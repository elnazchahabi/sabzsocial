# social/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
# مدل User سفارشی خودتان را import کنید
from .models import User, Post, Comment 

class UserRegisterForm(UserCreationForm):
    class Meta:
        # این خط به فرم می‌گوید که از مدل User سفارشی شما استفاده کند
        model = User 
        fields = ('username', 'first_name', 'last_name', 'email', 'date_of_birth', 'bio', 'photo', 'job', 'phone')


class UserEditForm(UserChangeForm):
    class Meta:
        # این فرم هم باید به مدل User سفارشی شما اشاره کند
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'date_of_birth', 'bio', 'photo', 'job', 'phone')


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'description', 'tags', 'published']


class LoginForm(AuthenticationForm):
    username = forms.CharField(max_length=250, required=True, label="نام کاربری")
    password = forms.CharField(widget=forms.PasswordInput, required=True, label="رمز عبور")


class TicketForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        label="نام و نام خانوادگی",
        widget=forms.TextInput(attrs={'placeholder': 'نام شما'})
    )
    email = forms.EmailField(
        label="ایمیل",
        widget=forms.EmailInput(attrs={'placeholder': 'example@example.com'})
    )
    phone = forms.CharField(
        max_length=11,
        label="شماره تلفن",
        widget=forms.TextInput(attrs={'placeholder': '09123456789'})
    )
    subject = forms.CharField(
        max_length=150,
        label="موضوع",
        widget=forms.TextInput(attrs={'placeholder': 'موضوع تیکت'})
    )
    message = forms.CharField(
        label="متن پیام",
        widget=forms.Textarea(attrs={'placeholder': 'متن پیام شما'})
    )


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'نظر خود را بنویسید...',
                'class': 'form-control',
            }),
        }
        labels = {
            'body': '',
        }