from django.db import models
from django.contrib.auth.models import User


class Poll(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Position(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='positions')
    name = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.name} ({self.poll.title})"


class Candidate(models.Model):
    position = models.ForeignKey(Position, on_delete=models.CASCADE, related_name='candidates')
    name = models.CharField(max_length=200)
    photo = models.ImageField(upload_to='candidates_photos/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} for {self.position.name}"


class Vote(models.Model):
    voter = models.ForeignKey(User, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='votes')  # 👈 add this
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.voter.username} voted for {self.candidate.name} in {self.poll.title}"