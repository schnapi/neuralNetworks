from ninja import ModelSchema, Schema
from pydantic import Field

from .models import NeuralNetwork, TrainingSession


# Neural Network Schemas
class LayerConfig(Schema):
    """Schema for neural network layer configuration"""

    layer_type: str = Field(..., description="Type of layer (dense, conv2d, lstm, etc.)")
    units: int | None = Field(None, description="Number of units/neurons in the layer")
    activation: str | None = Field(None, description="Activation function")
    dropout_rate: float | None = Field(None, ge=0.0, le=1.0, description="Dropout rate")
    filters: int | None = Field(None, description="Number of filters for convolutional layers")
    kernel_size: list[int] | None = Field(None, description="Kernel size for convolutional layers")


class HyperparametersConfig(Schema):
    """Schema for neural network hyperparameters"""

    learning_rate: float = Field(0.001, gt=0.0, description="Learning rate for training")
    batch_size: int = Field(32, gt=0, description="Batch size for training")
    optimizer: str = Field("adam", description="Optimizer algorithm")
    loss_function: str = Field("categorical_crossentropy", description="Loss function")
    metrics: list[str] = Field(default_factory=lambda: ["accuracy"], description="Training metrics")


class NeuralNetworkIn(Schema):
    """Schema for creating a new neural network"""

    name: str = Field(..., min_length=1, max_length=200)
    description: str | None = None
    architecture: str = Field(..., pattern="^(feedforward|cnn|rnn|lstm)$")
    layers_config: list[LayerConfig] = Field(..., min_items=1)
    hyperparameters: HyperparametersConfig = Field(default_factory=HyperparametersConfig)
    total_epochs: int = Field(100, gt=0, le=10000)


class NeuralNetworkOut(ModelSchema):
    """Schema for neural network output"""

    training_progress: float | None = None  # Computed field for training progress percentage

    class Meta:
        model = NeuralNetwork
        fields = [
            "id",
            "name",
            "description",
            "architecture",
            "layers_config",
            "hyperparameters",
            "status",
            "training_accuracy",
            "validation_accuracy",
            "training_loss",
            "validation_loss",
            "epochs_completed",
            "total_epochs",
            "created_at",
            "updated_at",
            "training_started_at",
            "training_completed_at",
        ]

    @staticmethod
    def resolve_training_progress(obj):
        """Calculate training progress as percentage"""
        if obj.total_epochs > 0:
            return (obj.epochs_completed / obj.total_epochs) * 100
        return 0.0


class NeuralNetworkUpdate(Schema):
    """Schema for updating neural network configuration"""

    name: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = None
    layers_config: list[LayerConfig] | None = None
    hyperparameters: HyperparametersConfig | None = None
    total_epochs: int | None = Field(None, gt=0, le=10000)


class TrainingSessionOut(ModelSchema):
    """Schema for training session output"""

    class Meta:
        model = TrainingSession
        fields = [
            "id",
            "epoch",
            "training_loss",
            "training_accuracy",
            "validation_loss",
            "validation_accuracy",
            "learning_rate",
            "timestamp",
        ]


class TrainingStartRequest(Schema):
    """Schema for starting training request"""

    dataset_path: str | None = Field(None, description="Path to training dataset")
    validation_split: float = Field(0.2, ge=0.0, le=0.5, description="Validation data split ratio")
    save_checkpoints: bool = Field(True, description="Whether to save model checkpoints")


class TrainingStopRequest(Schema):
    """Schema for stopping training request"""

    save_current_state: bool = Field(True, description="Whether to save current training state")


class NeuralNetworkTrainResponse(Schema):
    originalData: list[float]
    trainPredictions: list[float]
    trainActual: list[float]
    trainLosses: list[float]
    trainMse: float
    testMse: float
    testPredictions: list[float]
    testActual: list[float]


# Response Schemas
class MessageOut(Schema):
    message: str


class ErrorOut(Schema):
    error: str
    details: dict | None = None
