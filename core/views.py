from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .forms import SignupForm, ItemForm
from .models import Item, Notification
from django.contrib import messages
from django.utils import timezone

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Signup successful. Please log in.")
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'core/signup.html', {'form': form})

from django.contrib.auth.views import LoginView, LogoutView

class CustomLoginView(LoginView):
    template_name = 'core/login.html'

@login_required
def home(request):
    # show options and list of items
    filter_type = request.GET.get('type')  # 'lost' or 'found'
    if filter_type in ['lost', 'found']:
        items = Item.objects.filter(item_type=filter_type).order_by('-created_at')
    else:
        items = Item.objects.all().order_by('-created_at')
    return render(request, 'core/home.html', {'items': items, 'filter_type': filter_type})

@login_required
def post_item(request):
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.poster = request.user
            item.save()
            messages.success(request, "Your item was posted.")
            return redirect('home')
    else:
        form = ItemForm()
    return render(request, 'core/post_item.html', {'form': form})

@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, 'core/item_detail.html', {'item': item})

@login_required
def mark_found(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if item.poster == request.user:
        messages.error(request, "You cannot mark your own item as found here.")
        return redirect('item_detail', pk=pk)
    if not item.is_found:
        item.is_found = True
        item.found_by = request.user
        item.found_at = timezone.now()
        item.save()
        messages.success(request, "Marked as found. The poster has been notified.")
    else:
        messages.info(request, "This item is already marked as found.")
    return redirect('item_detail', pk=pk)

@login_required
def profile(request):
    user_items = request.user.items.order_by('-created_at')
    found_items = request.user.found_items.order_by('-found_at')
    notifications = request.user.notifications.order_by('-created_at')[:50]
    return render(request, 'core/profile.html', {
        'user_items': user_items,
        'found_items': found_items,
        'notifications': notifications
    })

@login_required
def notifications_view(request):
    notifications = request.user.notifications.order_by('-created_at')
    return render(request, 'core/notifications.html', {'notifications': notifications})

@login_required
def mark_notification_read(request, nid):
    n = get_object_or_404(Notification, pk=nid, user=request.user)
    n.is_read = True
    n.save()
    return redirect('notifications')
