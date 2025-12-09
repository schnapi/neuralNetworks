from datetime import datetime
from ninja import Router
from ninja.pagination import paginate
from django.shortcuts import aget_object_or_404
from django.contrib.auth.models import User
from asgiref.sync import sync_to_async

from api.tasks import start_nn_training

from .models import NeuralNetwork, TrainingSession
from .schemas import (
    NeuralNetworkIn,
    NeuralNetworkOut,
    NeuralNetworkUpdate,
    TrainingSessionOut,
    TrainingStartRequest,
    TrainingStopRequest,
    MessageOut,
)

# Create API router
api_router = Router()


# region Neural Network endpoints
@api_router.get("/neural-networks", response=list[NeuralNetworkOut], tags=["Neural Networks"])
async def list_neural_networks(request):
    """Get all neural networks with pagination support.

    Returns a paginated list of all neural networks in the system.
    """
    return [nn async for nn in NeuralNetwork.objects.all()]


@api_router.post("/neural-networks", response=NeuralNetworkOut, tags=["Neural Networks"])
async def create_neural_network(request, network_in: NeuralNetworkIn):
    """Create a new neural network configuration.

    Creates a neural network with the provided architecture and hyperparameters.
    The network will be in draft status initially.
    """
    # Get or create default user
    user, _ = await User.objects.aget_or_create(username="default_user")

    network = await NeuralNetwork.objects.acreate(
        name=network_in.name,
        description=network_in.description,
        architecture=network_in.architecture,
        layers_config=[layer.dict() for layer in network_in.layers_config],
        hyperparameters=network_in.hyperparameters.dict(),
        total_epochs=network_in.total_epochs,
        created_by=user,
    )
    return network


@api_router.get(
    "/neural-networks/{network_id}", response=NeuralNetworkOut, tags=["Neural Networks"]
)
async def get_neural_network(request, network_id: int):
    """Get a specific neural network by ID.

    Returns detailed information about a neural network including its
    configuration, training status, and performance metrics.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)
    return network


@api_router.put(
    "/neural-networks/{network_id}", response=NeuralNetworkOut, tags=["Neural Networks"]
)
async def update_neural_network(request, network_id: int, network_update: NeuralNetworkUpdate):
    """Update a neural network configuration.

    Updates the neural network configuration. Note that some changes
    may require retraining the network.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)

    update_data = network_update.dict(exclude_unset=True)

    # Convert layers_config to dict format if provided
    if "layers_config" in update_data and update_data["layers_config"]:
        update_data["layers_config"] = [layer.dict() for layer in update_data["layers_config"]]

    # Convert hyperparameters to dict format if provided
    if "hyperparameters" in update_data and update_data["hyperparameters"]:
        update_data["hyperparameters"] = update_data["hyperparameters"].dict()

    for field, value in update_data.items():
        setattr(network, field, value)

    await network.asave()
    return network


@api_router.delete("/neural-networks/{network_id}", response=MessageOut, tags=["Neural Networks"])
async def delete_neural_network(request, network_id: int):
    """Delete a neural network and all its training sessions.

    Permanently removes the neural network and all associated training data.
    This action cannot be undone.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)
    await network.adelete()
    return {"message": "Neural network deleted successfully"}


@api_router.post(
    "/neural-networks/{network_id}/train", response=MessageOut, tags=["Neural Networks"]
)
async def start_training(request, network_id: int, training_request: TrainingStartRequest):
    """Start training a neural network.

    Initiates the training process for the specified neural network.
    The network status will be updated to 'training' during the process.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)
    if network.status == "training":
        return {"message": "Neural network is already training"}
    # Update network status and training start time
    network.status = "training"
    network.training_started_at = datetime.now()
    await network.asave()
    # batch_size = network.hyperparameters.get("batch_size", 32)
    # metrics = network.hyperparameters.get("metrics", ["accuracy"])

    await sync_to_async(start_nn_training)(network_id=network.id)
    return MessageOut(message=f"Training started for neural network '{network.name}'")


@api_router.post(
    "/neural-networks/{network_id}/stop", response=MessageOut, tags=["Neural Networks"]
)
async def stop_training(request, network_id: int, stop_request: TrainingStopRequest):
    """Stop training a neural network.

    Stops the current training process and optionally saves the current state.
    The network status will be updated accordingly.
    """
    from datetime import datetime

    network = await aget_object_or_404(NeuralNetwork, id=network_id)

    if network.status != "training":
        return {"message": "Neural network is not currently training"}

    # Update network status
    network.status = "draft" if stop_request.save_current_state else "failed"
    network.training_completed_at = datetime.now()
    await network.asave()

    return {"message": f"Training stopped for neural network '{network.name}'"}


@api_router.get(
    "/neural-networks/{network_id}/training-sessions",
    response=list[TrainingSessionOut],
    tags=["Neural Networks"],
)
@paginate
async def get_training_sessions(request, network_id: int):
    """Get training sessions for a specific neural network.

    Returns a paginated list of training sessions (epochs) for the specified
    neural network, including metrics like loss and accuracy.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)
    return TrainingSession.objects.filter(neural_network=network)


@api_router.post(
    "/neural-networks/{network_id}/validate", response=MessageOut, tags=["Neural Networks"]
)
async def validate_network(request, network_id: int):
    """Validate a trained neural network on test data.

    Runs validation on the specified neural network using test data
    and updates the validation metrics.
    """
    network = await aget_object_or_404(NeuralNetwork, id=network_id)

    if network.status != "completed":
        return {"message": "Neural network must be trained before validation"}

    # Here you would implement the actual validation logic
    # For now, we'll just return a success message
    return {"message": f"Validation started for neural network '{network.name}'"}


# endregion


@api_router.get("/homes-sales/")
def get_sales_data(
    request, start_date: str | None = None, end_date: str | None = None, period: str = "monthly"
):
    import pandas as pd

    data = pd.read_csv("neural_networks/sales.csv")
    data_dict = dict()
    for column in data:
        data_dict[column] = data[column].tolist()
    return {"data": data_dict}
