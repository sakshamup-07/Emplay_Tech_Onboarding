from django.http import HttpResponse
from django.shortcuts import render

def ff(request):
    return render(request , 'home.html')
def about(request):
    return render(request , 'about.html')
def career(request):
    return render(request , 'career.html')