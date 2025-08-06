from django.shortcuts import render

# Create your views here.
def index(request):
    return HttpResponse("Chat app index")





def chat_view(request, username):
    # منطق مربوط به چت با کاربر username
    context = {'username': username}
    return render(request, 'chat/chat_view.html', context)
