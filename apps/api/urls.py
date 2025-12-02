from django.urls import path, include


urlpatterns = [
    path('auth/', include('apps.users.api.auth_urls')),
    path('users/', include('apps.users.api.urls')),
    path('kindergartens/', include('apps.kindergartens.api.urls')),
    path('applications/', include('apps.applications.api.urls')),
    path('attendance/', include('apps.attendance.api.urls')),
    path('schedules/', include('apps.schedule.api.urls')),
    path('menus/', include('apps.menu.api.urls')),
]