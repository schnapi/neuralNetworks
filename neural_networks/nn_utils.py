import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import mean_squared_error, mean_absolute_error


def train_neural_network(
    epochs: int,
    optimizer: torch.optim.Optimizer,
    model: nn.Module,
    loss_function: nn.modules.loss._Loss,
    trainX,
    trainY,
    callback_progress=lambda progress: None,
):
    train_losses = []
    for i in range(epochs):
        optimizer.zero_grad()  # Clear gradients
        # Forward pass - use None for fresh hidden/cell states each epoch
        y_pred, _ = model(trainX, None)
        # y_pred, hidden = model(trainX, hidden)  # Forward pass
        # hidden = hidden.detach()  # Detach hidden state to prevent backprop through entire history
        loss = loss_function(y_pred, trainY)  # Calculate loss
        loss.backward()  # Backward pass
        optimizer.step()
        # Store loss
        train_losses.append(loss.item())
        if i % 200 == 0:
            print(f"Epoch {i:4d}/{epochs}, Loss: {loss.item():.6f}")
        callback_progress(progress=i)
    print(f"Final loss: {loss.item():.6f}")
    return train_losses


def predict_test_data(model, testX, testY, sc):
    model.eval()
    with torch.no_grad():
        test_predictions, _ = model(testX, None)
    test_predictions_original = sc.inverse_transform(test_predictions.numpy())
    testY_original = sc.inverse_transform(testY.numpy())
    return test_predictions, test_predictions_original, testY_original


def plot_predictions_vs_actual(
    model,
    training_data,
    train_predictions_original,
    test_predictions_original,
    testY_original,
    sc,
    train_size,
    seq_length,
    verbose=True,
):
    # Calculate test metrics
    test_mse = mean_squared_error(testY_original, test_predictions_original)
    test_mae = mean_absolute_error(testY_original, test_predictions_original)
    test_rmse = np.sqrt(test_mse)

    if verbose:
        print("Test Set Performance:")
        print(f"MSE: {test_mse:.2f}")
        print(f"MAE: {test_mae:.2f}")
        print(f"RMSE: {test_rmse:.2f}")

    plt.figure(figsize=(15, 10))
    plt.subplot(2, 2, 1)
    full_data_original = sc.inverse_transform(training_data)
    plt.plot(
        range(len(full_data_original)), full_data_original, "b-", label="Original Data", alpha=0.7
    )

    # Plot training predictions (offset by window size)
    train_start_idx = seq_length
    train_end_idx = train_start_idx + len(train_predictions_original)
    plt.plot(
        range(train_start_idx, train_end_idx),
        train_predictions_original,
        "r-",
        label="Training Predictions",
        alpha=0.8,
    )

    # Plot test predictions
    test_start_idx = train_size + seq_length
    test_end_idx = test_start_idx + len(test_predictions_original)
    plt.plot(
        range(test_start_idx, test_end_idx),
        test_predictions_original,
        "g-",
        label="Test Predictions",
        alpha=0.8,
    )

    model_name = type(model).__name__
    plt.axvline(
        x=train_size + seq_length, color="k", linestyle="--", alpha=0.5, label="Train/Test Split"
    )
    plt.title(f"{model_name} Predictions vs Actual Data")
    plt.xlabel("Time Steps")
    plt.ylabel("Sales")
    plt.legend()
    plt.grid(True)

    plt.subplot(2, 2, 2)
    plt.plot(testY_original, "b-", label="Actual Test Data", marker="o", markersize=4)
    plt.plot(
        test_predictions_original,
        "r-",
        label=f"{model_name} Test Predictions",
        marker="s",
        markersize=4,
        alpha=0.7,
    )
    plt.title("Test Set: Predictions vs Actual")
    plt.xlabel("Test Sample")
    plt.ylabel("Sales")
    plt.legend()
    plt.grid(True)

    plt.subplot(2, 2, 3)
    residuals = testY_original.flatten() - test_predictions_original.flatten()
    plt.plot(residuals, "ro-", alpha=0.7)
    plt.axhline(y=0, color="k", linestyle="--", alpha=0.5)
    plt.title("Test Prediction Residuals")
    plt.xlabel("Test Sample")
    plt.ylabel("Prediction Error")
    plt.grid(True)

    plt.subplot(2, 2, 4)
    plt.scatter(testY_original, test_predictions_original, alpha=0.7)
    plt.plot(
        [testY_original.min(), testY_original.max()],
        [testY_original.min(), testY_original.max()],
        "r--",
        alpha=0.8,
    )
    plt.xlabel("Actual Sales")
    plt.ylabel("Predicted Sales")
    plt.title("Predicted vs Actual (Test Set)")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return test_mse, test_mae, test_rmse
