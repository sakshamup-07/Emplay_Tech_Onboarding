from django.shortcuts import render , redirect
from django.contrib.auth.forms import UserCreationForm , AuthenticationForm
from django.contrib.auth import login , logout

app_name = 'users'


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('posts')
    else:
        form = UserCreationForm()
    return render(request, 'users/register.html' , {"user_form" : form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            # Log the user in
            user = form.get_user()
            login(request, user)
            return redirect('posts')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {"login_form" : form})
def logout_view(request):
    # Log the user out
    logout(request)
    return redirect('posts')
     
     