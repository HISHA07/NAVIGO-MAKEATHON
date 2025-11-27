
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from .models import StopModel, BusRouteNumberModel, RouteStopModel
from .serializers import (
    StopSerializer, 
    StopCreateSerializer,
    BusRouteSerializer, 
    BusRouteCreateSerializer,
    RouteStopCreateSerializer, 
    BulkRouteStopCreateSerializer, 
    RouteStopSerializer,
    ConnectionRouteSerializer

)

# CREATE VIEWS
class StopCreateAPIView(APIView):
    """
    Create a new stop
    """
    def post(self, request):
        serializer = StopCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class StopBulkCreateAPIView(APIView):
    """
    Create multiple stops at once
    """
    def post(self, request):
        stops_data = request.data.get('stops', [])
        serializer = StopCreateSerializer(data=stops_data, many=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BusRouteCreateAPIView(APIView):
    """
    Create a new bus route
    """
    def post(self, request):
        serializer = BusRouteCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class RouteStopCreateAPIView(APIView):
    """
    Add a stop to a route with sequence
    """
    def post(self, request):
        serializer = RouteStopCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response(
                    {"error": str(e)}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BulkRouteStopsCreateAPIView(APIView):
    """
    Add multiple stops to a route at once
    """
    def post(self, request):
        serializer = BulkRouteStopCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    route_id = serializer.validated_data['route_id']
                    stops_data = serializer.validated_data['stops']
                    
                    route = BusRouteNumberModel.objects.get(id=route_id)
                    
                    
                    route_stops = []
                    for stop_data in stops_data:
                        route_stop = RouteStopModel(
                            route=route,
                            stop_id=stop_data['stop_id'],
                            sequence=stop_data['sequence']
                        )
                        route_stops.append(route_stop)
                    
                    RouteStopModel.objects.bulk_create(route_stops)
                    
                    # Return the updated route with all stops
                    route_serializer = BusRouteSerializer(route)
                    return Response(route_serializer.data, status=status.HTTP_201_CREATED)
                    
            except Exception as e:
                return Response(
                    {"error": str(e)}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# UPDATE VIEWS
class StopUpdateAPIView(APIView):
    """
    Update a stop
    """
    def put(self, request, stop_id):
        try:
            stop = StopModel.objects.get(id=stop_id)
        except StopModel.DoesNotExist:
            return Response(
                {"error": "Stop not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = StopCreateSerializer(stop, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BusRouteUpdateAPIView(APIView):
    """
    Update a bus route
    """
    def put(self, request, route_id):
        try:
            route = BusRouteNumberModel.objects.get(id=route_id)
        except BusRouteNumberModel.DoesNotExist:
            return Response(
                {"error": "Route not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = BusRouteCreateSerializer(route, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# DELETE VIEWS
class StopDeleteAPIView(APIView):
    """
    Delete a stop
    """
    def delete(self, request, stop_id):
        try:
            stop = StopModel.objects.get(id=stop_id)
            stop.delete()
            return Response(
                {"message": "Stop deleted successfully"}, 
                status=status.HTTP_204_NO_CONTENT
            )
        except StopModel.DoesNotExist:
            return Response(
                {"error": "Stop not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )

class BusRouteDeleteAPIView(APIView):
    """
    Delete a bus route
    """
    def delete(self, request, route_id):
        try:
            route = BusRouteNumberModel.objects.get(id=route_id)
            route.delete()
            return Response(
                {"message": "Route deleted successfully"}, 
                status=status.HTTP_204_NO_CONTENT
            )
        except BusRouteNumberModel.DoesNotExist:
            return Response(
                {"error": "Route not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )

class RouteStopDeleteAPIView(APIView):
    """
    Remove a stop from a route
    """
    def delete(self, request):
        route_id = request.GET.get('route_id')
        stop_id = request.GET.get('stop_id')
        
        if not route_id or not stop_id:
            return Response(
                {"error": "Please provide both route_id and stop_id"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            route_stop = RouteStopModel.objects.get(route_id=route_id, stop_id=stop_id)
            route_stop.delete()
            return Response(
                {"message": "Stop removed from route successfully"}, 
                status=status.HTTP_204_NO_CONTENT
            )
        except RouteStopModel.DoesNotExist:
            return Response(
                {"error": "Route-stop relationship not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
class AllRoutesAPIView(APIView):
    """
    Get all bus routes
    """
    def get(self, request):
        routes = BusRouteNumberModel.objects.all()
        serializer = BusRouteSerializer(routes, many=True)
        return Response(serializer.data)
    
class RouteStopsAPIView(APIView):
    """
    Query all stops in a specific route
    """
    def get(self, request, route_id=None):
        # can take  both route ID and bus number as input
        if route_id:
            try:
                if route_id.isdigit():
                    route = BusRouteNumberModel.objects.get(id=route_id)
                else:
                    route = BusRouteNumberModel.objects.get(bus_number=route_id)
            except BusRouteNumberModel.DoesNotExist:
                return Response(
                    {"error": "Route not found"}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            route_id = request.GET.get('route_id')
            bus_number = request.GET.get('bus_number')
            
            if route_id:
                try:
                    route = BusRouteNumberModel.objects.get(id=route_id)
                except BusRouteNumberModel.DoesNotExist:
                    return Response(
                        {"error": "Route not found"}, 
                        status=status.HTTP_404_NOT_FOUND
                    )
            elif bus_number:
                try:
                    route = BusRouteNumberModel.objects.get(bus_number=bus_number)
                except BusRouteNumberModel.DoesNotExist:
                    return Response(
                        {"error": "Route not found"}, 
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                return Response(
                    {"error": "Please provide either route_id or bus_number"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        route_stops = RouteStopModel.objects.filter(route=route).select_related('stop')
        serializer = RouteStopSerializer(route_stops, many=True)
        return Response({
            'route_id': route.id,
            'bus_number': route.bus_number,
            'stops': serializer.data
        })
    
class StopRoutesAPIView(APIView):
    """
    Query all routes that go through a given stop
    """
    def get(self, request, stop_id=None):
        if stop_id:
            try:
                if stop_id.isdigit():
                    stop = StopModel.objects.get(id=stop_id)
                else:
                    stop = StopModel.objects.get(name=stop_id)
            except StopModel.DoesNotExist:
                return Response(
                    {"error": "Stop not found"}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Get stop from query parameters
            stop_id = request.GET.get('stop_id')
            stop_name = request.GET.get('stop_name')
            
            if stop_id:
                try:
                    stop = StopModel.objects.get(id=stop_id)
                except StopModel.DoesNotExist:
                    return Response(
                        {"error": "Stop not found"}, 
                        status=status.HTTP_404_NOT_FOUND
                    )
            elif stop_name:
                try:
                    stop = StopModel.objects.get(name=stop_name)
                except StopModel.DoesNotExist:
                    return Response(
                        {"error": "Stop not found"}, 
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                return Response(
                    {"error": "Please provide either stop_id or stop_name"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Get all routes that pass through this stop
        route_stops = RouteStopModel.objects.filter(stop=stop).select_related('route')
        routes = [rs.route for rs in route_stops]
        
        serializer = BusRouteSerializer(routes, many=True)
        return Response({
            'stop_id': stop.id,
            'stop_name': stop.name,
            'routes': serializer.data
        })

class ConnectionRoutesAPIView(APIView):
    """
    Find connection routes between two stops when no direct route exists
    """
    def get(self, request):
        from_stop_id = request.GET.get('from_stop')
        to_stop_id = request.GET.get('to_stop')
        
        if not from_stop_id or not to_stop_id:
            return Response(
                {"error": "Please provide both from_stop and to_stop parameters"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            if from_stop_id.isdigit():
                from_stop = StopModel.objects.get(id=from_stop_id)
            else:
                from_stop = StopModel.objects.get(name=from_stop_id)
                
            if to_stop_id.isdigit():
                to_stop = StopModel.objects.get(id=to_stop_id)
            else:
                to_stop = StopModel.objects.get(name=to_stop_id)
        except StopModel.DoesNotExist:
            return Response(
                {"error": "One or both stops not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # check for direct routes
        from_routes = BusRouteNumberModel.objects.filter(
            routestopmodel__stop=from_stop
        ).distinct()
        to_routes = BusRouteNumberModel.objects.filter(
            routestopmodel__stop=to_stop
        ).distinct()
        
        direct_routes = from_routes.filter(id__in=to_routes.values_list('id', flat=True))
        
        if direct_routes.exists():
            direct_serializer = BusRouteSerializer(direct_routes, many=True)
            return Response({
                'direct_routes_available': True,
                'direct_routes': direct_serializer.data,
                'connection_routes': []
            })
        
        # Find connection routes (similar to connecting flights)
        connection_routes = self.find_connection_routes(from_stop, to_stop)
        
        return Response({
            'direct_routes_available': False,
            'direct_routes': [],
            'connection_routes': connection_routes
        })
    
    def find_connection_routes(self, from_stop, to_stop):
        """
        Find routes that can connect from_stop to to_stop with one transfer
        """
        connection_routes = []
        
        # get all routes that pass through from_stop
        from_routes = BusRouteNumberModel.objects.filter(
            routestopmodel__stop=from_stop
        ).distinct()
        
        # get all routes that pass through to_stop
        to_routes = BusRouteNumberModel.objects.filter(
            routestopmodel__stop=to_stop
        ).distinct()
        
        # figure out which  common stops are there in fom_routes and to_routes
        for from_route in from_routes:
            from_route_stops = StopModel.objects.filter(
                routestopmodel__route=from_route
            ).exclude(id=from_stop.id)
            
            for to_route in to_routes:
                if from_route.id == to_route.id:
                    continue  # skip same routes to avoid duplication
                    
                common_stops = from_route_stops.filter(
                    routestopmodel__route=to_route
                ).exclude(id=to_stop.id)
                
                for transfer_stop in common_stops:
                    total_stops = (
                        RouteStopModel.objects.filter(
                            route=from_route, 
                            stop=transfer_stop
                        ).first().sequence -
                        RouteStopModel.objects.filter(
                            route=from_route, 
                            stop=from_stop
                        ).first().sequence +
                        RouteStopModel.objects.filter(
                            route=to_route, 
                            stop=to_stop
                        ).first().sequence -
                        RouteStopModel.objects.filter(
                            route=to_route, 
                            stop=transfer_stop
                        ).first().sequence
                    )
                    
                    connection_routes.append({
                        'from_route': from_route,
                        'to_route': to_route,
                        'transfer_stop': transfer_stop,
                        'total_stops': abs(total_stops)
                    })
        
        connection_routes.sort(key=lambda x: x['total_stops'])
        
        serializer = ConnectionRouteSerializer(connection_routes, many=True)
        return serializer.data