from ipaddress import ip_address

from django.contrib.auth import logout, authenticate, login, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.shortcuts import render, redirect
from .models import Group, Trainer_info, News, Abonement
from .filters import GroupFilter, Trainer_InfoFilter, AbonementFilter
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .forms import CreateUserForm, UserUpdateForm, NewsForm


import random
import json


def registerPage(request):
    form = CreateUserForm()

    if request.method == "POST":
        form = CreateUserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')

    return render(request, 'main/register.html', {'form': form})

def loginPage(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')

    return render(request, 'main/login.html')

def logoutUser(request):
    logout(request)
    return redirect('login')

def main(request):
    return render(request, 'main/main.html')


def abonements(request):
    # Получаем абонементы без привязанного клиента (idClient = null)
    # Или все абонементы, если нужно показывать и другие
    abonements = Abonement.objects.filter(idClient__isnull=True)

    # Применяем фильтры, если они есть
    myFilter = AbonementFilter(request.GET, queryset=abonements)
    abonements = myFilter.qs

    context = {
        'abonements': abonements,
        'myFilter': myFilter,
    }
    return render(request, 'main/abonements.html', context)

def groups(request):
    groups = Group.objects.all()

    myFilter = GroupFilter(request.GET, queryset=groups)
    groups = myFilter.qs

    return render(request, 'main/groups.html',
                  {'groups': groups,
                   'myFilter': myFilter})

def trainers(request):
    trainers_info = Trainer_info.objects.all()

    myFilter = Trainer_InfoFilter(request.GET, queryset=trainers_info)
    trainers_info = myFilter.qs

    return render(request, 'main/trainers.html',
                  {'trainers_info': trainers_info,
                   'myFilter': myFilter})

def contacts(request):
    return render(request, 'main/contacts.html')


def news(request):
    news_list = News.objects.order_by('-date')
    paginator = Paginator(news_list, 6)  # 6 новостей на странице

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'main/news.html', {'news_list': page_obj})


@login_required
def profile(request):
    user = request.user
    active_abonement = None
    update_form = UserUpdateForm(instance=user)
    password_form = PasswordChangeForm(user)

    if request.method == 'POST':
        if 'update_profile' in request.POST:
            update_form = UserUpdateForm(request.POST, instance=user)
            if update_form.is_valid():
                update_form.save()
                messages.success(request, 'Профиль успешно обновлен!')
                return redirect('profile')

        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)  # Важно для сохранения сессии
                messages.success(request, 'Пароль успешно изменен!')
                return redirect('profile')
            else:
                messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')

    # Получаем активный абонемент пользователя
    try:
        active_abonement = Abonement.objects.filter(
            idClient=user,
            is_active=True
        ).first()
    except:
        pass

    context = {
        'user': user,
        'active_abonement': active_abonement,
        'update_form': update_form,
        'password_form': password_form,
    }

    return render(request, 'main/profile.html', context)


@login_required
@require_POST
@csrf_exempt
def buy_abonement(request):
    """
    Обработчик покупки абонемента
    """
    try:
        data = json.loads(request.body)
        abonement_id = data.get('abonement_id')

        # Получаем абонемент
        abonement = Abonement.objects.get(id=abonement_id)

        # Проверяем, что абонемент свободен
        if abonement.idClient:
            return JsonResponse({
                'success': False,
                'error': 'Абонемент уже занят'
            })

        # Проверяем, что пользователь авторизован
        if not request.user.is_authenticated:
            return JsonResponse({
                'success': False,
                'error': 'Требуется авторизация'
            })

        # Обновляем абонемент
        abonement.idClient = request.user
        abonement.receiptNum = random.randint(100000, 999999)
        abonement.buyDate = timezone.now()
        abonement.is_active = True
        abonement.save()

        return JsonResponse({
            'success': True,
            'receipt_num': abonement.receiptNum,
            'message': 'Абонемент успешно приобретен'
        })

    except Abonement.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Абонемент не найден'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def is_staff(user):
    return user.is_staff

@login_required
@user_passes_test(is_staff)
def add_news(request):
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save(commit=False)
            news.author = request.user
            news.save()
            return redirect('news')
    else:
        form = NewsForm()
    return render(request, 'main/add_news.html', {'form': form})

@login_required
@user_passes_test(is_staff)
def edit_news(request, news_id):
    news = get_object_or_404(News, id=news_id)
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            form.save()
            return redirect('news')
    else:
        form = NewsForm(instance=news)
    return render(request, 'main/edit_news.html', {'form': form, 'news': news})

@login_required
@user_passes_test(is_staff)
def delete_news(request, news_id):
    news = get_object_or_404(News, id=news_id)
    if request.method == 'POST':
        news.delete()
        return redirect('news')
    return render(request, 'main/delete_news.html', {'news': news})