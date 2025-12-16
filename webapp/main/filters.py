import django_filters
from django import forms
from .models import *

class GroupFilter(django_filters.FilterSet):
    idTrainer = django_filters.ModelChoiceFilter(
        queryset=User.objects.all(),
        label='Тренер',
        field_name='idTrainer',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    # Также можно переименовать другие поля
    idGroupLevel = django_filters.ModelChoiceFilter(
        queryset=GroupLevel.objects.all(),
        label='Уровень группы',
        field_name='idGroupLevel',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    groupName = django_filters.CharFilter(
        lookup_expr='icontains',
        label='Название группы',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по названию'})
    )

    class Meta:
        model = Group
        fields = '__all__'
        exclude = ['max_participants', 'recruitment']


class Trainer_InfoFilter(django_filters.FilterSet):
    # Поле для поиска по имени
    search = django_filters.CharFilter(
        method='filter_search',
        label='Поиск тренера',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите имя, фамилию или специальность...'
        })
    )

    # Поле для фильтрации по виду спорта
    sport = django_filters.ModelChoiceFilter(
        queryset=Sport.objects.all(),
        label='Вид спорта',
        empty_label="Все виды спорта",
        method='filter_by_sport',
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Trainer_info
        fields = ['search', 'sport']

    def filter_search(self, queryset, name, value):
        from django.db.models import Q

        if value:
            return queryset.filter(
                Q(idTrainer__first_name__icontains=value) |
                Q(idTrainer__last_name__icontains=value) |
                Q(info__icontains=value)
            )
        return queryset

    def filter_by_sport(self, queryset, name, value):
        if value:
            from .models import SportTrainer
            # Получаем ID тренеров, которые преподают этот вид спорта
            trainer_ids = SportTrainer.objects.filter(
                idSport=value
            ).values_list('idTrainer_id', flat=True)

            return queryset.filter(idTrainer_id__in=trainer_ids)
        return queryset


class AbonementFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        method='filter_search',
        label='Поиск по названию или группе'
    )

    # Добавьте другие поля для фильтрации по необходимости
    group = django_filters.CharFilter(
        field_name='idGroup__groupName',
        lookup_expr='icontains',
        label='Группа'
    )

    pricelist = django_filters.CharFilter(
        field_name='idPricelist__name',
        lookup_expr='icontains',
        label='Тип абонемента'
    )

    class Meta:
        model = Abonement
        fields = ['search', 'group', 'pricelist']

    def filter_search(self, queryset, name, value):
        """Поиск по нескольким полям"""
        return queryset.filter(
            Q(idGroup__groupName__icontains=value) |
            Q(idPricelist__name__icontains=value) |
            Q(idGroup__idTrainer__first_name__icontains=value) |
            Q(idGroup__idTrainer__last_name__icontains=value)
        )