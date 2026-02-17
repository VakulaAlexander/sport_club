from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Sport(models.Model):
    sportName = models.CharField(max_length=45)

    class Meta:
        verbose_name = "Вид спорта"
        verbose_name_plural = "Виды спорта"

    def __str__(self):
        return self.sportName


# class Trainers(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     trainerPhone = models.CharField(max_length=45, null=True)
#     description = models.TextField(blank=True, null=True)
#
#     class Meta:
#         verbose_name = "Тренер"
#         verbose_name_plural = "Тренеры"
#
#     def __str__(self):
#         return f"{self.user.first_name} {self.user.last_name}"


class SportTrainer(models.Model):
    idSport = models.ForeignKey(Sport, on_delete=models.CASCADE)
    idTrainer = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Спорт-тренер"
        verbose_name_plural = "Спорт-тренеры"
        unique_together = ('idSport', 'idTrainer')

    def __str__(self):
        return f"{self.idSport} - {self.idTrainer}"


class Duration(models.Model):
    duration = models.CharField(max_length=45)

    class Meta:
        verbose_name = "Длительность"
        verbose_name_plural = "Длительности"

    def __str__(self):
        return self.duration


class Pricelist(models.Model):
    idSportTrainer = models.ForeignKey(SportTrainer, on_delete=models.CASCADE)
    idDuration = models.ForeignKey(Duration, on_delete=models.CASCADE)
    Price = models.IntegerField()

    class Meta:
        verbose_name = "Прайс-лист"
        verbose_name_plural = "Прайс-лист"

    def __str__(self):
        return f"{self.idSportTrainer} - {self.Price} руб."


class GroupLevel(models.Model):
    GroupLevel = models.CharField(max_length=45)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Уровень группы"
        verbose_name_plural = "Уровни групп"

    def __str__(self):
        return self.GroupLevel

class News(models.Model):
    title = models.CharField(max_length=100)
    text = models.TextField()
    news_image = models.ImageField(null=True, upload_to='news_images')
    date = models.DateField(null=True, verbose_name="Дата публикации")
    author = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        verbose_name = "Новость"
        verbose_name_plural = "Новости"

    def __str__(self):
        return self.title

class Trainer_info(models.Model):
    phone_num = models.CharField(max_length=20)
    work_experience = models.IntegerField(null=True)
    photo = models.ImageField(null=True, upload_to='images')
    idTrainer = models.ForeignKey(User, on_delete=models.CASCADE)
    info = models.TextField(null=True)

    def get_sport(self):
        # Получаем первый связанный объект SportTrainer для этого тренера
        sport_trainer = SportTrainer.objects.filter(idTrainer=self.idTrainer).first()
        if sport_trainer:
            return sport_trainer.idSport
        return None

    def get_trainer_mail(self):
        if self.idTrainer.email:
            return self.idTrainer.email
        else:
            return "Почта не указана"

    def get_trainer_name(self):
        if self.idTrainer.first_name and self.idTrainer.last_name:
            return f"{self.idTrainer.first_name} {self.idTrainer.last_name}"
        else:
            return self.idTrainer.username

    class Meta:
        verbose_name = "Тренер"
        verbose_name_plural = "Тренера"

    def __str__(self):
        return self.idTrainer.username

class Group(models.Model):
    idGroupLevel = models.ForeignKey(GroupLevel, on_delete=models.CASCADE)
    groupName = models.CharField(max_length=100)
    idTrainer = models.ForeignKey(User, on_delete=models.CASCADE)
    max_participants = models.IntegerField(blank=True, null=True)
    recruitment = models.BooleanField()

    class Meta:
        verbose_name = "Группа"
        verbose_name_plural = "Группы"

    def get_gym_name(self):
        schedule = Schedule.objects.filter(idGroup=self).first()

        if schedule and schedule.idGym:
            return schedule.idGym.gymName
        return "Зал не указан"


    def get_schedule_days(self):
        schedules = Schedule.objects.filter(idGroup=self)

        schedule_list = []
        for schedule in schedules:
            day_info = f"{schedule.idDays.Day}: {schedule.start_time.strftime('%H:%M')}-{schedule.end_time.strftime('%H:%M')}"
            schedule_list.append(day_info)

        return ", ".join(schedule_list) if schedule_list else "Расписание не установлено"

    def get_sport_by_trainer(self):
        sport_trainer = SportTrainer.objects.filter(idTrainer=self.idTrainer).first()
        if sport_trainer:
            return sport_trainer.idSport
        return None

    def get_active_members_count(self):
        return self.abonement_set.filter(is_active=True).count()

    def __str__(self):
        return self.groupName


# class Client(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     clientPhone = models.CharField(max_length=45, blank=True, null=True)
#     clientMail = models.EmailField()
#
#     class Meta:
#         verbose_name = "Клиент"
#         verbose_name_plural = "Клиенты"
#
#     def __str__(self):
#         return f"{self.user.first_name} {self.user.last_name}"


class Abonement(models.Model):
    idPricelist = models.ForeignKey(Pricelist, on_delete=models.CASCADE)
    idGroup = models.ForeignKey(Group, on_delete=models.CASCADE)
    idClient = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    receiptNum = models.IntegerField(null=True, blank=True)
    buyDate = models.DateTimeField(default=timezone.now, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Абонемент"
        verbose_name_plural = "Абонементы"

    def get_group_info(self):
        group = self.idGroup

        trainer_name = f"{group.idTrainer.first_name} {group.idTrainer.last_name}"
        gym_name = group.get_gym_name()
        schedule = group.get_schedule_days()
        sport = group.get_sport_by_trainer()

        return {
            'trainer': trainer_name,
            'gym': gym_name,
            'schedule': schedule,
            'sport': sport
        }

    def get_pricelist_name(self):
        return self.idPricelist.name if hasattr(self.idPricelist, 'name') else "Абонемент"

    def __str__(self):
        return f"Абонемент #{self.receiptNum} - {self.idClient}"


class Gym(models.Model):
    gymName = models.CharField(max_length=45)
    gymAdress = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Зал"
        verbose_name_plural = "Залы"

    def __str__(self):
        return self.gymName


class Days(models.Model):
    Day = models.CharField(max_length=30)

    class Meta:
        verbose_name = "День"
        verbose_name_plural = "Дни"

    def __str__(self):
        return self.Day


class Schedule(models.Model):
    idGym = models.ForeignKey(Gym, on_delete=models.CASCADE)
    idDays = models.ForeignKey(Days, on_delete=models.CASCADE)
    idGroup = models.ForeignKey(Group, on_delete=models.CASCADE)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        verbose_name = "Расписание"
        verbose_name_plural = "Расписание"

    def __str__(self):
        return f"{self.idGroup} - {self.idDays} {self.start_time}"