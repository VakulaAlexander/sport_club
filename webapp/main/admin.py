from django.contrib import admin
from .models import (Sport, SportTrainer,
                     Duration, Pricelist, GroupLevel,
                     Group, Abonement,
                     Gym, Days, Schedule,
                     Trainer_info, News)

# Register your models here.
admin.site.register(Sport)
admin.site.register(SportTrainer)
admin.site.register(Duration)
admin.site.register(Pricelist)
admin.site.register(GroupLevel)
admin.site.register(Group)
admin.site.register(Abonement)
admin.site.register(Gym)
admin.site.register(Days)
admin.site.register(Schedule)
admin.site.register(Trainer_info)
admin.site.register(News)