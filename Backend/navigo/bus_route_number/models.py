from django.db import models
from stops.models import StopModel
# from route_stops.models import RouteStopModel
# Create your models here.

class BusRouteNumberModel(models.Model):#gives bus route number alongside the id (route stop sequence)
    bus_number = models.CharField(max_length=20, unique=True)    
    stops = models.ManyToManyField(StopModel, through='route_stops.RouteStopModel')

    def __str__(self):
        return self.bus_number
