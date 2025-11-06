from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegistrationForm, LoginForm, AdminRegisterForm, LinkChildForm
from .models import User, ParentChild
from django.urls import reverse
from django.http import JsonResponse, HttpResponseForbidden
from functions.models import MoodEntry, Appointment, AdvicePost
from django.utils import timezone
from datetime import datetime, timedelta, date
from django.db.models import Avg
from django.views.decorators.csrf import csrf_exempt
import json

# Landing Page
def landing_page(request):
    return render(request, 'users/landing.html')

# General Registration for Patients, Parents, Counselors
def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegistrationForm()
    return render(request, "users/register.html", {"form": form})

# Separate Admin Registration View
def register_admin(request):
    if request.method == "POST":
        form = AdminRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = AdminRegisterForm()
    return render(request, "users/admin_register.html", {"form": form})

# Login View — Auto Role Redirect
def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        dashboard_url = reverse(f"{user.role}_dashboard")
        return redirect(dashboard_url)
    return render(request, "users/login.html", {"form": form})

# Logout
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# DASHBOARDS
@login_required
def patient_dashboard(request):
    if request.user.role != 'patient':
        return HttpResponseForbidden("You do not have permission to access this page.")

    seven_days_ago = timezone.now() - timedelta(days=7)
    moods = MoodEntry.objects.filter(patient=request.user).order_by('-submitted_at')
    recent_moods = moods.filter(submitted_at__gte=seven_days_ago)
    average_mood = recent_moods.aggregate(Avg('mood_level'))['mood_level__avg'] or 0

    today = datetime.today().date()
    future_appointments = Appointment.objects.filter(patient=request.user, date__gte=today).order_by('date')
    upcoming_count = future_appointments.count()

    return render(request, 'dashboards/dashboard_patient.html', {
        'moods': moods,
        'appointments': future_appointments,
        'average_mood': average_mood,
        'upcoming_count': upcoming_count,
    })

@login_required
def parent_dashboard(request):
    if request.user.role != 'parent':
        return redirect('login')

    linked_children = ParentChild.objects.filter(parent=request.user).select_related('child')
    search_results = None

    if request.method == 'POST':
        if 'unlink_child_id' in request.POST:
            unlink_id = request.POST.get('unlink_child_id')
            ParentChild.objects.filter(parent=request.user, child_id=unlink_id).delete()
            return redirect('parent_dashboard')
        elif 'link_child_id' in request.POST:
            child_id = request.POST.get('link_child_id')
            try:
                child = User.objects.get(id=child_id, role='patient')
                ParentChild.objects.get_or_create(parent=request.user, child=child)
            except User.DoesNotExist:
                pass
            return redirect('parent_dashboard')
        elif 'search' in request.POST:
            request.session['search_term'] = request.POST.get('search', '').strip()
            return redirect('parent_dashboard')

    search_term = request.session.pop('search_term', None)
    if search_term:
        search_results = User.objects.filter(
            role='patient',
            full_name__icontains=search_term
        ).exclude(child_links__parent=request.user)

    child_stats = {}
    today = date.today()
    week_ago = timezone.now() - timedelta(days=7)

    for link in linked_children:
        child = link.child
        avg_mood = MoodEntry.objects.filter(
            patient=child, submitted_at__gte=week_ago
        ).aggregate(avg=Avg('mood_level'))['avg'] or 0

        session_count = Appointment.objects.filter(
            patient=child, date__gte=today
        ).count()

        child_stats[child.id] = {
            'avg_mood': round(avg_mood, 1),
            'session_count': session_count,
        }

    return render(request, 'dashboards/dashboard_parent.html', {
        'linked_children': linked_children,
        'search_results': search_results,
        'child_stats': child_stats
    })

@login_required
def counselor_dashboard(request):
    if request.user.role != 'counselor':
        return redirect('login')

    today = timezone.now().date()
    upcoming_appointments = Appointment.objects.filter(
        counselor=request.user,
        date__gte=today,
        status='approved'
    ).select_related('patient').order_by('date', 'time')

    recent_moods = MoodEntry.objects.filter(
        patient__appointments__counselor=request.user
    ).order_by('-submitted_at').select_related('patient').distinct()[:5]

    context = {
        'advice_count': AdvicePost.objects.filter(counselor=request.user).count(),
        'total_appointments': Appointment.objects.filter(counselor=request.user).count(),
        'pending_appointments': Appointment.objects.filter(counselor=request.user, status='pending').count(),
        'upcoming_appointments': upcoming_appointments,
        'recent_moods': recent_moods,
    }

    return render(request, 'dashboards/dashboard_counselor.html', context)

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('login')

    return render(request, 'dashboards/dashboard_admin.html', {
        'user_count': User.objects.count(),
        'article_count': AdvicePost.objects.count(),
        'session_count': Appointment.objects.filter(date=timezone.now().date()).count()
    })

@login_required
def delete_mood(request, mood_id):
    if request.user.role != 'patient':
        return redirect('dashboard')
    MoodEntry.objects.filter(id=mood_id, patient=request.user).delete()
    return redirect('patient_dashboard')

# ✅ NEW: API-Based Register
@csrf_exempt
def api_register(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            username = data.get("username")
            password = data.get("password")
            email = data.get("email", "")

            if User.objects.filter(username=username).exists():
                return JsonResponse({"error": "Username already exists"}, status=400)

            user = User.objects.create_user(username=username, password=password, email=email)
            return JsonResponse({"message": "User registered successfully"}, status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Invalid method"}, status=405)

# ✅ NEW: API-Based Login
@csrf_exempt
def api_login(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            username = data.get("username")
            password = data.get("password")

            user = authenticate(username=username, password=password)
            if user is not None:
                return JsonResponse({"message": "Login successful", "role": user.role}, status=200)
            else:
                return JsonResponse({"error": "Invalid credentials"}, status=401)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Invalid method"}, status=405)
