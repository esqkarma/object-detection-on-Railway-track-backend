import smtplib

from datetime import date
from django.contrib.auth import authenticate, login,logout
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.core.files.storage import FileSystemStorage
from django.forms import model_to_dict
from django.http import JsonResponse
from django.shortcuts import render, redirect
from myapp.models import *
import random

from datetime import datetime
from django.contrib.auth.decorators import login_required




def currdate():
    now = datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


def home(request):
    return  render(request,'index.html')

def login_get(request):
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return  redirect('/myapp/login_get/')

def login_post(request):
    uname = request.POST['uname']
    pwd = request.POST['pass']
    u = authenticate(username=uname,password=pwd)
    if u is not None:
        login(request,u)
        if u.groups.filter(name='admin').exists():
            return redirect('/myapp/admin_home/')
    else:
        messages.error(request, 'Invalid username or password.')
    return redirect('/myapp/login_get/')

@login_required
def admin_home(request):

    return render(request, 'admin/admin_home.html',)

@login_required
def admin_view_obstacles(request):
    al = Alerts.objects.filter(type='obstacle').order_by('-date_time')
    return  render(request,'admin/admin_obstacle_alert.html',{'alerts':al})
@login_required
def admin_view_criminals(request):
    al = Alerts.objects.filter(type='criminal').order_by('-date_time')
    return  render(request,'admin/admin_criminal_alert.html',{'alerts':al})


@login_required
def admin_get_police(request):
    p = Railway_police.objects.all()
    return  render(request,'admin/admin_view_police.html',{'station':p})


@login_required
def admin_post_police(request):
    if request.method == 'POST':
        name = request.POST['name']
        phone = request.POST['phone']
        email = request.POST['email']
        incharge = request.POST['incharge']

        if User.objects.filter(username=email).exists() or Railway_police.objects.filter(place=name).exists():
            messages.error(request, 'Station Already Exists')
            return redirect('/myapp/admin_post_police/')
        else:

            pwd = random.randint(00000, 99999)
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login("RailwaySecurity.com", " eugnxtyylwtqwlav")  # App Password
            to = email
            subject = "Test Email"
            body = "Your new password is " + str(pwd)
            msg = f"Subject: {subject}\n\n{body}"
            server.sendmail("s@gmail.com", to, msg)  # Disconnect from the server
            server.quit()
            u = User.objects.create_user(username=email, password=pwd)
            u.save()
            u.groups.add(Group.objects.get(name='police'))
            s = Railway_police(place=name, number=phone, mail=email, incharge=incharge, LOGIN=u)
            s.save()
            print(pwd)

            return redirect('/myapp/admin_post_police/')
    return render(request, 'admin/admin_add_police.html')


@login_required
def admin_update_police(request,id):
    p = Railway_police.objects.get(id=id)
    if request.method == 'POST':
        name = request.POST['name']
        phone = request.POST['phone']
        email = request.POST['email']
        incharge = request.POST['incharge']
        p.place = name
        p.number = phone
        p.mail = email
        p.incharge = incharge
        p.save()
        return  redirect('/myapp/admin_get_police/')

    return  render(request,'admin/admin_update_police.html',{'station':p})

@login_required
def admin_delete_police(request,id):
    p = Railway_police.objects.get(id=id)
    u = User.objects.get(id=p.LOGIN_id)
    u.delete()
    p.delete()
    messages.success(request,'DELETED SUCCESSFULLY')

    return  redirect('/myapp/admin_get_police/')


@login_required
def admin_get_authority(request):
    p = Authority.objects.all()
    return  render(request,'admin/admin_view_authority.html',{'authority':p})


@login_required
def admin_post_authority(request):
    if request.method == 'POST':
        name = request.POST['name']
        phone = request.POST['phone']
        email = request.POST['email']
        station = request.POST['station']

        if User.objects.filter(username=email).exists() or Authority.objects.filter(name=name).exists():
            messages.error(request, 'Authority Already Exists')
            return redirect('/myapp/admin_post_authority/')
        else:

            pwd = random.randint(00000, 99999)
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login("leagaladvisorteam@gmail.com", " eugnxtyylwtqwlav")  # App Password
            to = email
            subject = "Test Email"
            body = "Your new password is " + str(pwd)
            msg = f"Subject: {subject}\n\n{body}"
            server.sendmail("s@gmail.com", to, msg)  # Disconnect from the server
            server.quit()
            u = User.objects.create_user(username=email, password=pwd)
            u.save()
            u.groups.add(Group.objects.get(name='authority'))
            s = Authority(name=name, phone=phone, email=email, station_name=station, LOGIN=u)
            s.save()

            return redirect('/myapp/admin_post_authority/')
    return render(request, 'admin/admin_add_authority.html')


@login_required
def admin_update_authority(request,id):
    p = Authority.objects.get(id=id)
    if request.method == 'POST':
        name = request.POST['name']
        phone = request.POST['phone']
        email = request.POST['email']
        station = request.POST['station']
        p.name = name
        p.number = phone
        p.mail = email
        p.station_name = station
        p.save()
        return  redirect('/myapp/admin_get_authority/')

    return  render(request,'admin/admin_update_authority.html',{'authority':p})

@login_required
def admin_delete_authority(request,id):
    p = Authority.objects.get(id=id)
    u = User.objects.get(id=p.LOGIN_id)
    u.delete()
    p.delete()
    messages.success(request,'DELETED SUCCESSFULLY')

    return  redirect('/myapp/admin_get_authority/')




@login_required
def admin_get_complaint(request):
    c = Complaint.objects.all().order_by('-id')
    if request.method == 'POST':
        id = request.POST['cid']
        d = Complaint.objects.get(id=id)
        rply = request.POST['reply']
        d.reply = rply
        d.save()
    return  render(request,'admin/admin_view_complaint.html',{'complaint':c})






######################### Authority and Police ###################################

def userLogin(request):
    uname = request.POST.get('uname')
    pwd = request.POST.get('pass')

    user = authenticate(username=uname, password=pwd)
    if user is not None:
        login(request, user)
        if user.groups.filter(name='authority').exists():
            try:
                u = Authority.objects.get(LOGIN_id=user.id)
                return JsonResponse({
                    'status': 'success',
                    'utype':'authority',
                    'user':model_to_dict(u)

                })
            except Authority.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'User details not found'})

        elif user.groups.filter(name='police').exists():
            try:
                p = Railway_police.objects.get(LOGIN_id=user.id)
                return JsonResponse({
                    'status': 'success',
                    'utype':'police',
                    'user': model_to_dict(p)

                })
            except Authority.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'User details not found'})
    return JsonResponse({'status': 'error', 'message': 'Invalid username or password'})









################## AUTHORITY ############################

def addComplaint(request):
    complaint = request.POST.get('complaint')
    uid = request.POST['uid']


    cmp = Complaint(  )
    cmp.complaint=complaint
    cmp.AUTHORITY_id=uid
    cmp.date_time=currdate()
    cmp.reply='pending'

    cmp.save()
    return JsonResponse({'status': '200', 'message': 'complaint added'})


def complaints(request):
    uid = request.POST['uid']
    comp = Complaint.objects.filter(AUTHORITY_id =uid).values().order_by('-id')
    print(list(comp))
    return JsonResponse({'complaint': list(comp)})

def deleteComplaint(request):
    cid = request.POST['cid']
    c = Complaint.objects.get(id=cid)
    c.delete()
    return JsonResponse({'stadsf':'sdf'})

def authViewProfile(request):
    uid = request.POST['uid']
    auth = Authority.objects.get(id=uid)

    profile_data = {

        'name': auth.name,
        'station_name': auth.station_name,
        'phone': auth.phone,
        'email': auth.email,
        # add any other fields you need
    }
    print(profile_data)

    return JsonResponse({'profile': profile_data})



############################# POLICE ##########################

def uploadImage(request):
    photo = request.FILES['photo']
    uid = request.POST['uid']
    name = request.POST['name']
    place = request.POST['place']

    # Save uploaded file
    fs = FileSystemStorage()

    date=datetime.now().strftime('%Y%m%d%H%M%S')+'.jpg'
    filename = fs.save(date, photo)
    c = Criminal()
    c.name=name
    c.place=place
    c.image=filename
    c.save()
    return JsonResponse({'status':'success'})



def criminals(request):
    criminal = Criminal.objects.all().values().order_by('-id')

    return JsonResponse({'criminals': list(criminal)})


def deleteCriminal(request):
    cid = request.POST['cid']
    c = Criminal.objects.get(id=cid)
    c.delete()
    return JsonResponse({'stadsf':'sdf'})

def viewAlerts(request):
    alerts = Alerts.objects.all().values().order_by('-id')

    criminal_alerts = []
    obstacle_alerts = []
    for a in alerts:
        if a['type'] == 'criminal':
            try:
                crim = Criminal.objects.filter(id=a['CRIMINAL_id']).values(
                    'id', 'name','place', 'image'
                ).first()

                # Merge alert and criminal data manually
                merged = dict(a)
                merged['criminal_details'] = crim if crim else {}
                criminal_alerts.append(merged)

            except Criminal.DoesNotExist:
                a['criminal_details'] = {}
                criminal_alerts.append(a)

        elif a['type'] == 'obstacle':
            obstacle_alerts.append(a)

    print(criminal_alerts)
    return JsonResponse({
        'criminal_alerts': list(criminal_alerts),
        'obstacle_alerts': list(obstacle_alerts),
    })


def viewProfile(request):
    uid = request.POST.get('uid')
    try:
        prof = Railway_police.objects.get(id=uid)
        data = {
            'profile': [{
                'place': prof.place,
                'phone': prof.number,
                'email': prof.mail,
                'incharge': prof.incharge,
            }]
        }
        return JsonResponse(data)
    except Railway_police.DoesNotExist:
        return JsonResponse({'error': 'Profile not found'}, status=404)


