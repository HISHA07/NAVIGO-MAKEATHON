from django.db import models



# Create your models here.
class StopModel(models.Model): #record the details of each stop
    name = models.CharField(max_length=100, unique=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    def __str__(self):
        return self.name
    


class BusRouteNumberModel(models.Model):#gives bus route number alongside the id (route stop sequence)
    bus_number = models.CharField(max_length=20, unique=True)    
    stops = models.ManyToManyField(StopModel, through='RouteStopModel')

    def __str__(self):
        return self.bus_number
    

    
class RouteStopModel(models.Model):#
    route = models.ForeignKey(BusRouteNumberModel, on_delete=models.CASCADE)
    stop = models.ForeignKey(StopModel, on_delete=models.CASCADE)
    sequence = models.PositiveIntegerField()

    class Meta:
        ordering = ['sequence']
        unique_together = ('route', 'stop')
        unique_together = ('route', 'sequence')

    

    def __str__(self):
        return f"{self.route.bus_number} - {self.stop.name} (Seq: {self.sequence})"