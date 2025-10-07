from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Poll, Position, Candidate, Vote


# ----------------------------
# 🧩 Student Registration
# ----------------------------
def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm')

        # Validation checks
        if password != confirm:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        # Create user
        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Registration successful! You can now log in.")
        return redirect('login')

    return render(request, 'polls/register.html')


# ----------------------------
# 🔐 Student Login
# ----------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('poll_list')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')

    return render(request, 'polls/login.html')


# ----------------------------
# 🚪 Logout
# ----------------------------
def logout_view(request):
    logout(request)
    return redirect('login')


# ----------------------------
# 🗳️ List of Active Polls
# ----------------------------
@login_required
def poll_list(request):
    polls = Poll.objects.filter(
        is_active=True,
        start_date__lte=timezone.now(),
        end_date__gte=timezone.now()
    )
    return render(request, 'polls/poll_list.html', {'polls': polls})


# ----------------------------
# 📋 Poll Detail & Voting
# ----------------------------
@login_required
def poll_detail(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    positions = poll.positions.all()

    if request.method == 'POST':
        for position in positions:
            candidate_id = request.POST.get(str(position.id))
            if candidate_id:
                candidate = Candidate.objects.get(id=candidate_id)
                # Prevent multiple votes in same poll for same position
                existing_vote = Vote.objects.filter(
                    voter=request.user,
                    poll=poll,
                    candidate__position=position
                ).first()

                if not existing_vote:
                    Vote.objects.create(
                        voter=request.user,
                        candidate=candidate,
                        poll=poll
                    )

        messages.success(request, "Your votes have been submitted successfully!")
        return redirect('poll_results', poll_id=poll.id)

    return render(request, 'polls/poll_detail.html', {
        'poll': poll,
        'positions': positions
    })


# ----------------------------
# 📊 Poll Results
# ----------------------------
@login_required
def poll_results(request, poll_id):
    poll = get_object_or_404(Poll, id=poll_id)
    positions = poll.positions.all()
    results = []

    for position in positions:
        candidates = Candidate.objects.filter(position=position)
        candidate_votes = [
            {
                'candidate': c,
                'votes': Vote.objects.filter(candidate=c, poll=poll).count()
            }
            for c in candidates
        ]
        results.append({'position': position, 'candidates': candidate_votes})

    return render(request, 'polls/poll_results.html', {
        'poll': poll,
        'results': results
    })

