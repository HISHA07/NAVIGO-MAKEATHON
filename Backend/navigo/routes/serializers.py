from rest_framework import serializers
from .models import StopModel, BusRouteNumberModel, RouteStopModel

# class StopSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = StopModel
#         fields = ['id', 'name', 'latitude', 'longitude']

# class RouteStopSerializer(serializers.ModelSerializer):
#     stop = StopSerializer(read_only=True)
#     stop_id = serializers.PrimaryKeyRelatedField(
#         queryset=StopModel.objects.all(), 
#         source='stop', 
#         write_only=True
#     )
    
#     class Meta:
#         model = RouteStopModel
#         fields = ['id', 'stop', 'stop_id', 'sequence']

# class BusRouteSerializer(serializers.ModelSerializer):
#     stops = RouteStopSerializer(source='routestopmodel_set', many=True, read_only=True)
    
#     class Meta:
#         model = BusRouteNumberModel
#         fields = ['id', 'bus_number', 'stops']
class StopSerializer(serializers.ModelSerializer):
    class Meta:
        model = StopModel
        fields = ['id', 'name', 'latitude', 'longitude']

class RouteStopSerializer(serializers.ModelSerializer):
    stop = StopSerializer(read_only=True)
    stop_id = serializers.PrimaryKeyRelatedField(
        queryset=StopModel.objects.all(), 
        source='stop', 
        write_only=True
    )
    
    class Meta:
        model = RouteStopModel
        fields = ['id', 'stop', 'stop_id', 'sequence']

class BusRouteSerializer(serializers.ModelSerializer):
    stops = RouteStopSerializer(source='routestopmodel_set', many=True, read_only=True)
    
    class Meta:
        model = BusRouteNumberModel
        fields = ['id', 'bus_number', 'stops']


class ConnectionRouteSerializer(serializers.Serializer):
    from_route = BusRouteSerializer()
    to_route = BusRouteSerializer()
    transfer_stop = StopSerializer()
    total_stops = serializers.IntegerField()
    
    def to_representation(self, instance):
        return {
            'from_route': BusRouteSerializer(instance['from_route']).data,
            'to_route': BusRouteSerializer(instance['to_route']).data,
            'transfer_stop': StopSerializer(instance['transfer_stop']).data,
            'total_stops': instance['total_stops']
        }
    

# class BusRouteWithStopsSerializer(serializers.ModelSerializer):
#     stops = RouteStopSerializer(source='routestopmodel_set', many=True, read_only=False)

#     class Meta:
#         model = BusRouteNumberModel
#         fields = ['id', 'bus_number', 'stops']

#     def create(self, validated_data):
#         stops_data = validated_data.pop('routestopmodel_set')
#         route = BusRouteNumberModel.objects.create(**validated_data)
#         for stop_data in stops_data:
#             RouteStopModel.objects.create(route=route, **stop_data)
#         return route

#     def update(self, instance, validated_data):
#         # For update, we might want to handle the stops as well, but let's not complicate.
#         # We can disallow update via this serializer or implement it.
#         # For now, we'll just update the bus_number and leave the stops unchanged.
#         instance.bus_number = validated_data.get('bus_number', instance.bus_number)
#         instance.save()
#         return instance
    

# serializers.py (add these to your existing serializers)
# from rest_framework import serializers
# from .models import StopModel, BusRouteNumberModel, RouteStopModel

# Existing serializers remain the same, adding write-specific ones

class StopCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = StopModel
        fields = ['id', 'name', 'latitude', 'longitude']
        extra_kwargs = {
            'latitude': {'required': False, 'allow_null': True},
            'longitude': {'required': False, 'allow_null': True}
        }
    
    def validate_name(self, value):
        """
        Check if a stop with this name already exists
        """
        if StopModel.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError("A stop with this name already exists.")
        return value

class BusRouteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusRouteNumberModel
        fields = ['id', 'bus_number']

class RouteStopCreateSerializer(serializers.ModelSerializer):
    route_id = serializers.IntegerField(write_only=True)
    stop_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = RouteStopModel
        fields = ['id', 'route_id', 'stop_id', 'sequence']
    
    def validate_route_id(self, value):
        try:
            BusRouteNumberModel.objects.get(id=value)
        except BusRouteNumberModel.DoesNotExist:
            raise serializers.ValidationError("Route with this ID does not exist.")
        return value
    
    def validate_stop_id(self, value):
        try:
            StopModel.objects.get(id=value)
        except StopModel.DoesNotExist:
            raise serializers.ValidationError("Stop with this ID does not exist.")
        return value

class BulkRouteStopCreateSerializer(serializers.Serializer): # everything with adding stops in bulk
    route_id = serializers.IntegerField()
    stops = serializers.ListField(
        child=serializers.DictField(
            child=serializers.IntegerField()
        )
    )
    
    def validate(self, data):
        route_id = data['route_id']
        stops = data['stops']
        
        # check if the route exists
        try:
            route = BusRouteNumberModel.objects.get(id=route_id)
        except BusRouteNumberModel.DoesNotExist:
            raise serializers.ValidationError({"route_id": "Route with this ID does not exist."})
        
        # check if all stops exist and sequences are unique
        stop_ids = [stop['stop_id'] for stop in stops]
        sequences = [stop['sequence'] for stop in stops]
        
        if len(sequences) != len(set(sequences)):
            raise serializers.ValidationError({"stops": "Sequence numbers must be unique within a route."})
        
        existing_stops = StopModel.objects.filter(id__in=stop_ids)
        if len(existing_stops) != len(stop_ids):
            found_ids = set(existing_stops.values_list('id', flat=True))
            missing_ids = set(stop_ids) - found_ids
            raise serializers.ValidationError({
                "stops": f"Stops with IDs {missing_ids} do not exist."
            })
        
        return data

# class StopSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = StopModel
#         fields = ['id', 'name', 'latitude', 'longitude']

# class RouteStopSerializer(serializers.ModelSerializer):
#     stop = StopSerializer(read_only=True)
#     stop_id = serializers.PrimaryKeyRelatedField(
#         queryset=StopModel.objects.all(), 
#         source='stop', 
#         write_only=True
#     )
    
#     class Meta:
#         model = RouteStopModel
#         fields = ['id', 'stop', 'stop_id', 'sequence']

# class BusRouteSerializer(serializers.ModelSerializer):
#     stops = RouteStopSerializer(source='routestopmodel_set', many=True, read_only=True)
    
#     class Meta:
#         model = BusRouteNumberModel
#         fields = ['id', 'bus_number', 'stops']