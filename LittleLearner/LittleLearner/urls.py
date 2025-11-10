"""
URL configuration for LittleLearner project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
import Authentication.views as auth_views
import Dashboard.views as dash_views
from django.conf.urls.static import static
from django.conf import settings
urlpatterns = [
    path('', auth_views.Main_Page, name='Main_Page'),
    path('admin/', admin.site.urls),
    path('signup/', auth_views.Signup_View, name='Signup'),
    path('children/', auth_views.Child_Profiles, name='Child_Profiles'),
    path('Children/Add/', auth_views.AddChild, name='AddChild'),
    path('Dashboard/<int:child_id>/', dash_views.Dashboard, name='Dashboard'),
    path('Test/<int:child_id>/', dash_views.Test, name='Test'),
    path('Beginner/<int:child_id>/', dash_views.Beginner, name='Beginner'),
    path('Intermediate/<int:child_id>/', dash_views.Intermediate, name='Intermediate'),
    path('Expert/<int:child_id>/', dash_views.Expert, name='Expert'),
    path('Animal/<int:child_id>/', dash_views.Animal, name='Animal'),
    
    path('Test/recognize/', dash_views.recognize_number, name='recognize_number'),
    path('Settings/', auth_views.ParentSettings, name='ParentSettings'),
    path('Settings/Delete/<int:child_id>/', auth_views.delete_child, name='delete_child'),
    path('Dashboard/<int:child_id>/Settings/', dash_views.Settings, name='Settings'),
    path('get_questions/<int:child_id>/<int:level>/', dash_views.get_questions, name='get_questions'),
    path('submit_test/<int:child_id>/<int:level>/', dash_views.submit_test, name='submit_test'),
    path("record_audio/", dash_views.record_audio_endpoint, name="record_audio"),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
