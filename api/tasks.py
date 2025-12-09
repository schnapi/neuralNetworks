import json
import logging
from background_task import background
from sklearn.metrics import mean_squared_error
from api.models import NeuralNetwork
from api.schemas import NeuralNetworkTrainResponse
from neural_networks import nn_models, nn_utils

# from myapp.models import TrainingData # import your model
# from myapp.nn_logic import start_training # your actual NN function
from websocket import create_connection

_log = logging.getLogger("tasks")


@background(schedule=0)
def start_nn_training(network_id: int):
    # 1. Fetch the data inside the task
    WEBSOCKET_HOST = "127.0.0.1" + ":6378"
    data = dict(type="nn_training", progress=1, network_id=network_id)
    try:
        ws = create_connection(f"ws://{WEBSOCKET_HOST}/ws/chat/", timeout=4)
        ws.send(json.dumps(data))
    except Exception as e:
        _log.error(f"Websocket error. {e}. Data: {data}. WEBSOCKET_HOST: {WEBSOCKET_HOST}")

    def send_progress_via_ws(progress: int):
        data = dict(type="nn_training", progress=progress, network_id=network_id)
        try:
            ws.send(json.dumps(data))
        except Exception as e:
            _log.error(f"Websocket error. {e}. Data: {data}. WEBSOCKET_HOST: {WEBSOCKET_HOST}")

    # start_training(training_data)

    data, trainX, trainY, testX, testY, test_size, scaler = nn_models.load_data(
        "neural_networks/sales.csv", sequence_length=10
    )
    network = NeuralNetwork.objects.get(id=network_id)
    res = train_model(
        network.total_epochs,
        learning_rate=network.hyperparameters.get("learning_rate", 0.001),
        optimizer=network.hyperparameters.get("optimizer", "adam"),
        loss_function=network.hyperparameters.get("loss_function", "MSELoss"),
        trainX=trainX,
        trainY=trainY,
        testX=testX,
        testY=testY,
        scaler=scaler,
        data=data,
        architecture=network.architecture,
        callback_progress=send_progress_via_ws,
    )
    network.status = "completed"
    network.save()
    ws.send(
        json.dumps(
            res.dict()
            | dict(type="nn_results", network_id=network_id, network_status=network.status)
        )
    )
    ws.close()  # type: ignore


def train_model(
    epochs: int,
    learning_rate: float,
    optimizer,
    loss_function: str,
    trainX,
    trainY,
    testX,
    testY,
    scaler,
    data,
    architecture: str = "lstm",
    callback_progress=lambda progress: None,
):
    if architecture == "lstm":
        pass
    model = nn_models.LSTMModel(input_size=1, hidden_size=50, num_layers=1)
    import torch
    import torch.nn as nn

    if optimizer == "sgd":
        optimizer = torch.optim.SGD(model.parameters(), lr=learning_rate)
    else:
        optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)

    if loss_function == "CrossEntropyLoss":
        loss_function = nn.CrossEntropyLoss()
    else:
        loss_function = nn.MSELoss()
    train_losses = nn_utils.train_neural_network(
        epochs=epochs,
        optimizer=optimizer,
        model=model,
        loss_function=loss_function,
        trainX=trainX,
        trainY=trainY,
        callback_progress=callback_progress,
    )

    with torch.no_grad():
        train_predictions, _ = model(trainX, None)
    # Convert back to original scale for visualization
    train_predictions_original = scaler.inverse_transform(train_predictions.numpy())
    trainY_original = scaler.inverse_transform(trainY.numpy())
    mse = mean_squared_error(trainY_original, train_predictions_original)
    # test_mae = mean_absolute_error(testY_original, test_predictions_original)
    test_predictions, test_predictions_original, testY_original = nn_utils.predict_test_data(
        model, testX, testY, scaler
    )
    test_mse = mean_squared_error(testY_original, test_predictions_original)

    return NeuralNetworkTrainResponse(
        originalData=data.flatten().tolist(),
        trainPredictions=train_predictions_original.flatten().tolist(),
        trainActual=trainY_original.flatten().tolist(),
        trainLosses=train_losses,
        trainMse=mse,
        testMse=test_mse,
        testPredictions=test_predictions_original.flatten().tolist(),
        testActual=testY_original.flatten().tolist(),
    )
