from django.db import models
from django.contrib.auth.models import User


class NeuralNetwork(models.Model):
    """Neural Network model for storing network configurations and training history"""

    ARCHITECTURE_CHOICES = [
        ("feedforward", "Feedforward"),
        ("cnn", "Convolutional Neural Network"),
        ("rnn", "Recurrent Neural Network"),
        ("lstm", "Long Short-Term Memory"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("training", "Training"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    architecture = models.CharField(
        max_length=20, choices=ARCHITECTURE_CHOICES, default="feedforward"
    )
    layers_config = models.JSONField(default=dict)  # Store layer configuration as JSON
    hyperparameters = models.JSONField(default=dict)  # Store hyperparameters as JSON
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    # Training metrics
    training_accuracy = models.FloatField(null=True, blank=True)
    validation_accuracy = models.FloatField(null=True, blank=True)
    training_loss = models.FloatField(null=True, blank=True)
    validation_loss = models.FloatField(null=True, blank=True)
    epochs_completed = models.IntegerField(default=0)
    total_epochs = models.IntegerField(default=100)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    training_started_at = models.DateTimeField(null=True, blank=True)
    training_completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.architecture})"


class TrainingSession(models.Model):
    """Training session model for tracking individual training runs"""

    neural_network = models.ForeignKey(
        NeuralNetwork, on_delete=models.CASCADE, related_name="training_sessions"
    )
    epoch = models.IntegerField()
    training_loss = models.FloatField()
    training_accuracy = models.FloatField(null=True, blank=True)
    validation_loss = models.FloatField(null=True, blank=True)
    validation_accuracy = models.FloatField(null=True, blank=True)
    learning_rate = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        unique_together = ["neural_network", "epoch"]

    def __str__(self):
        return f"{self.neural_network.name} - Epoch {self.epoch}"
