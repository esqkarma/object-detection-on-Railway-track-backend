
from django.contrib import admin
from django.urls import path

from myapp import views

urlpatterns = [
    path('home/',views.home),
    path('login_get/',views.login_get),
    path('login_post/',views.login_post),
    path('logout/', views.logout_view),





    ###########  ADMIN  ##################
    path('admin_home/',views.admin_home),
    path('admin_get_police/',views.admin_get_police),
    path('admin_post_police/',views.admin_post_police),
    path('admin_update_police/<id>',views.admin_update_police),
    path('admin_delete_police/<id>',views.admin_delete_police),
    path('admin_get_authority/',views.admin_get_authority),
    path('admin_post_authority/', views.admin_post_authority),
    path('admin_update_authority/<id>',views.admin_update_authority),
    path('admin_delete_authority/<id>', views.admin_delete_authority),
    path('admin_get_complaint/', views.admin_get_complaint),
    path('admin_view_obstacle/', views.admin_view_obstacles),
path('admin_view_criminal/', views.admin_view_criminals),



    ############  Authority #################
    path('userlogin/',views.userLogin,name='userlogin/'),
    path('addComplaint/',views.addComplaint,name='addComplaint'),
    path('viewComplaint/',views.complaints,name='viewComplaint'),
    path('deleteComplaint/',views.deleteComplaint,name='deleteComplaint'),
    path('authViewProfile/',views.authViewProfile,name='authViewProfile'),





    ################   POLICE ###########################
    path('uploadImage/',views.uploadImage,name='uploadImage'),
    path('viewCriminals/',views.criminals,name='viewCriminal'),
    path('deleteCriminal/',views.deleteCriminal,name='deleteCriminal'),
    path('viewProfile/',views.viewProfile,name='viewProfile'),




    ################### Authority Police #############
    path('viewAlerts/', views.viewAlerts, name='viewAlerts'),
]
