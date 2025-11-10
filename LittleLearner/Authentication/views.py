from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import check_password  # For password validation
from .models import Parent, Child
from .forms import LoginForm, SignupForm, ChildForm, ParentForm
from datetime import date
import random

def delete_child(request, child_id):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    children = Child.objects.filter(parent=parent)
    child = Child.objects.get(id=child_id)
    form = ParentForm(instance=parent)
    context = {
        'children': children,
        'parent': parent,
        'form': form
    }
    if request.method == 'POST':
        child.delete()
        messages.success(request, 'Child has been deleted successfully!')
    return redirect('parent_profile')
def ParentSettings(request):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    children = Child.objects.filter(parent=parent)
    if request.method == 'POST':
        form = ParentForm(request.POST, instance=parent)
        if form.is_valid():
            form.save()
            return redirect('ParentSettings')  # Redirect to the profile page after saving
    else:
        form = ParentForm(instance=parent)
    context = {
        'children': children,
        'parent': parent,
        'form': form
    }
    return render(request, 'Authentication/ParentSetting.html', context)
def AddChild(request):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        age = request.POST['age']
        level = request.POST['level']
        joining_date = date.today()  # Automatically set today's date

        # Save the child
        Child.objects.create(
            parent=parent,
            first_name=first_name,
            last_name=last_name,
            age=age,
            level=level,
            joining_date=joining_date
        )
        return redirect('Child_Profiles')  # Redirect to a success page or another view
    context = {
        'parent': parent,
    }
    return render(request, 'Authentication/AddChild.html', context)
def Child_Profiles(request):
    if 'user_id' not in request.session:
        return redirect('Main_Page')
    user_id = request.session.get('user_id')  # Get the logged-in user ID from the session
    parent = Parent.objects.get(id=user_id)
    children = Child.objects.filter(parent=parent)
    avatars = [
        "bear.png", "cat.png", "chicken.png", "dinosaur.png", "hacker.png",
        "koala.png", "lion.png", "meerkat.png", "panda.png", "robot.png"
    ]

    children_with_avatars = []
    for child in children:
        children_with_avatars.append({
            'id': child.id,
            'first_name': child.first_name,
            'last_name': child.last_name,
            'avatar': "Avatar/" + random.choice(avatars)
        })

    context = {
        'children': children_with_avatars,
        'parent': parent,
    }
    return render(request, 'Authentication/ChildProfiles.html', context)
def Main_Page(request):
    error_message = ""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = Parent.objects.get(email=email)
                if check_password(password, user.password):  # Validate password
                    request.session['user_id'] = user.id  # Store user id in session
                    messages.success(request, f"Welcome, {user.first_name}!")
                    return redirect('Child_Profiles')  # Redirect to homepage or dashboard
                else:
                    error_message = "Wrong Password"
            except Parent.DoesNotExist:
                error_message = "User with this email does not exist."
    else:
        form = LoginForm()

    return render(request, 'Authentication/Login.html', {'form': form, 'error_message': error_message})


def Signup_View(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()  # Save the user
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('Main_Page')  # Redirect to login page
        else:
            messages.error(request, "Error in form submission. Please check and try again.")
    else:
        form = SignupForm()

    return render(request, 'Authentication/Signup.html', {'form': form})
