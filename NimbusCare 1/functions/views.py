from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import MoodEntry, Appointment, SessionReport, AdvicePost
from django.contrib.auth import get_user_model
from .forms import MoodEntryForm, AppointmentBookingForm, AdvicePostForm
from users.models import ParentChild
from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO
from django.utils import timezone
from django.utils.timezone import now
from datetime import timedelta, date
from django.http import HttpResponse
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth.hashers import make_password
User = get_user_model()


# 🧑‍⚕️ PATIENT

@login_required
def submit_mood(request):
    if request.user.role != 'patient':
        return redirect('login')

    if request.method == 'POST':
        form = MoodEntryForm(request.POST)
        if form.is_valid():
            mood_entry = form.save(commit=False)
            mood_entry.patient = request.user
            form.cleaned_data['mood_level'] = int(request.POST.get('mood_level'))  # ensure it's saved as integer
            mood_entry.save()
            return redirect('patient_dashboard')
    else:
        form = MoodEntryForm()

    return render(request, 'functions/patient/submit_mood.html', {'form': form})


@login_required
def book_appointment(request):
    if request.user.role != 'patient':
        return redirect('login')

    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.save()
            return redirect('patient_dashboard')
    else:
        form = AppointmentBookingForm()

    # ✅ Fetch all counselors
    counselors = User.objects.filter(role='counselor')

    return render(request, 'functions/patient/book_appointment.html', {
        'form': form,
        'counselors': counselors
    })

# 👨‍👩‍👧 PARENT

@login_required
def view_child_reports(request):
    if request.user.role != 'parent':
        return redirect('login')

    child_ids = ParentChild.objects.filter(parent=request.user).values_list('child_id', flat=True)

    reports = SessionReport.objects.filter(child__id__in=child_ids).select_related('child', 'counselor')

    return render(request, 'functions/parent/child_reports.html', {'reports': reports})

@login_required
def view_child_appointments(request):
    if request.user.role != 'parent':
        return redirect('login')

    child_ids = ParentChild.objects.filter(parent=request.user).values_list('child_id', flat=True)
    appointments = Appointment.objects.filter(patient__id__in=child_ids).select_related('patient', 'counselor').order_by('date')

    return render(request, 'functions/parent/child_appointments.html', {'appointments': appointments})

# 🧑‍🏫 COUNSELOR

@login_required
def manage_appointments(request):
    if request.user.role != 'counselor':
        return redirect('login')

    # Handle POST request (status update)
    if request.method == 'POST':
        appt_id = request.POST.get('id')
        new_status = request.POST.get('status')
        if new_status in ['approved', 'rejected', 'pending']:
            Appointment.objects.filter(id=appt_id, counselor=request.user).update(status=new_status)
        return redirect('manage_appointments')

    # Handle GET request with dynamic status filter
    status_filter = request.GET.get('status', 'pending')  # Default to 'pending' if not provided
    if status_filter not in ['pending', 'approved', 'rejected']:
        status_filter = 'pending'  # Fallback to safe default

    appointments = Appointment.objects.filter(
        counselor=request.user,
        status=status_filter
    ).select_related('patient').order_by('date', 'time')

    return render(request, 'functions/counselor/manage_appointments.html', {
        'appointments': appointments
    })
    
@login_required
def post_advice(request):
    if request.user.role != 'counselor':
        return redirect('login')
    if request.method == 'POST':
        form = AdvicePostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.counselor = request.user
            post.save()
            return redirect('counselor_dashboard')
    else:
        form = AdvicePostForm()
    return render(request, 'functions/counselor/post_advice.html', {'form': form})


# 🛡️ ADMIN

@login_required
def manage_advice_articles(request):
    if request.user.role != 'admin':
        return redirect('login')

    if request.method == 'POST':
        action = request.POST.get('action')
        post_id = request.POST.get('post_id')

        if action == 'delete' and post_id:
            AdvicePost.objects.filter(id=post_id).delete()
            messages.success(request, "Article deleted successfully.")

        elif action == 'create':
            title = request.POST.get('title')
            content = request.POST.get('content')
            counselor_id = request.POST.get('counselor_id')

            if title and content and counselor_id:
                counselor = User.objects.filter(id=counselor_id, role='counselor').first()
                if counselor:
                    AdvicePost.objects.create(
                        title=title,
                        content=content,
                        counselor=counselor
                    )
                    messages.success(request, "New article published.")
                else:
                    messages.error(request, "Invalid counselor selected.")
            else:
                messages.error(request, "All fields are required to publish an article.")

        return redirect('manage_advice_articles')

    posts = AdvicePost.objects.select_related('counselor').order_by('-posted_at')
    counselors = User.objects.filter(role='counselor')

    return render(request, 'functions/admin/manage_advice.html', {
        'posts': posts,
        'counselors': counselors
    })

@login_required
def manage_users(request):
    if request.user.role != 'admin':
        return redirect('login')

    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')

        if action == 'deactivate' and user_id:
            User.objects.filter(id=user_id).update(is_active=False)
            messages.success(request, "User deactivated.")

        elif action == 'activate' and user_id:
            User.objects.filter(id=user_id).update(is_active=True)
            messages.success(request, "User activated.")

        elif action == 'delete' and user_id:
            User.objects.filter(id=user_id).delete()
            messages.success(request, "User deleted.")

        elif action == 'update' and user_id:
            user = User.objects.get(id=user_id)
            user.full_name = request.POST.get('full_name')
            user.email = request.POST.get('email')
            user.role = request.POST.get('role')
            user.is_active = bool(int(request.POST.get('is_active')))
            user.save()
            messages.success(request, "User updated.")

        elif action == 'create':
            full_name = request.POST.get('full_name')
            username = request.POST.get('username')
            email = request.POST.get('email')
            role = request.POST.get('role')
            password = request.POST.get('password')

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            elif User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists.")
            else:
                User.objects.create(
                    full_name=full_name,
                    username=username,
                    email=email,
                    role=role,
                    password=make_password(password),
                    is_active=True
                )
                messages.success(request, "New user created.")

        return redirect('manage_users')

    users = User.objects.exclude(id=request.user.id).order_by('-date_joined')
    role_choices = User._meta.get_field('role').choices

    return render(request, 'functions/admin/manage_users.html', {
        'users': users,
        'role_choices': role_choices
    })
@login_required
def create_session_report(request, appointment_id):
    if request.user.role != 'counselor':
        return HttpResponseForbidden()

    appointment = get_object_or_404(Appointment, id=appointment_id, counselor=request.user)

    if request.method == 'POST':
        summary = request.POST.get('summary')
        SessionReport.objects.create(
            child=appointment.patient,
            counselor=request.user,
            session_date=appointment.date,
            summary=summary
        )
        return redirect('manage_appointments')  # or wherever

    return render(request, 'functions/counselor/session_report_form.html', {'appointment': appointment})


@login_required
def download_child_reports_pdf(request):
    if request.user.role != 'parent':
        return redirect('login')

    child_ids = ParentChild.objects.filter(parent=request.user).values_list('child_id', flat=True)
    reports = SessionReport.objects.filter(child__id__in=child_ids).select_related('child', 'counselor')

    template = get_template('functions/parent/report_pdf_template.html')
    html = template.render({'reports': reports, 'parent': request.user})

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="child_reports.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse('PDF generation failed', status=500)

    return response