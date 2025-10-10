
from django.urls import path
from . import views

urlpatterns = [
    # GET(read ) endpoints 
    path('routes/', views.AllRoutesAPIView.as_view(), name='all-routes'), #will give you aLL THE routes(bus numbers)
    path('routes/<str:route_id>/stops/', views.RouteStopsAPIView.as_view(), name='route-stops'),#will give you all the the stops in a particular route
    path('routes/stops/', views.RouteStopsAPIView.as_view(), name='route-stops-query'),#will give you all the the stops in a particular route but this one is with query parameters
    path('stops/<str:stop_id>/routes/', views.StopRoutesAPIView.as_view(), name='stop-routes'),#all routes that go through a given stop
    path('stops/routes/', views.StopRoutesAPIView.as_view(), name='stop-routes-query'),#same as above but using query parameters
    path('connections/', views.ConnectionRoutesAPIView.as_view(), name='connection-routes'),#will give you the connections
    


    # CREATE endpoints
    path('stops/create/', views.StopCreateAPIView.as_view(), name='stop-create'),
    path('stops/bulk-create/', views.StopBulkCreateAPIView.as_view(), name='stop-bulk-create'),
    path('routes/create/', views.BusRouteCreateAPIView.as_view(), name='route-create'),
    path('route-stops/create/', views.RouteStopCreateAPIView.as_view(), name='route-stop-create'),
    path('route-stops/bulk-create/', views.BulkRouteStopsCreateAPIView.as_view(), name='route-stops-bulk-create'),
    
    # UPDATE endpoints 
    path('stops/<int:stop_id>/update/', views.StopUpdateAPIView.as_view(), name='stop-update'),
    path('routes/<int:route_id>/update/', views.BusRouteUpdateAPIView.as_view(), name='route-update'),
    

    
    # DELETE endpoints 
    path('stops/<int:stop_id>/delete/', views.StopDeleteAPIView.as_view(), name='stop-delete'),
    path('routes/<int:route_id>/delete/', views.BusRouteDeleteAPIView.as_view(), name='route-delete'),
    path('route-stops/delete/', views.RouteStopDeleteAPIView.as_view(), name='route-stop-delete'),
]