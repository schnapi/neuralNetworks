import torch.nn as nn
import torch
from torch.autograd import Variable
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import numpy as np


class LSTMModel(nn.Module):
    def __init__(self, input_size=1, output_size=1, hidden_size=50, num_layers=1):
        super(LSTMModel, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x, hidden=None):
        # x shape: (batch_size, seq_length, input_size)
        lstm_out, hidden = self.lstm(x, hidden)
        last_output = lstm_out[:, -1, :]  # (batch_size, hidden_size)
        # Pass through fully connected layer
        prediction = self.fc(last_output)  # (batch_size, output_size)
        return prediction, hidden


def load_data(file_path, sequence_length=10):
    # Load dataset
    df = pd.read_csv(file_path)
    data = df.iloc[:, 1:2].values  # Assuming the target variable is in the second column

    # Normalize data
    scaler = MinMaxScaler(feature_range=(0, 1))
    data_normalized = scaler.fit_transform(data)

    # Create sequences -> sliding window
    x, y = [], []
    for i in range(len(data_normalized) - sequence_length):
        x.append(data_normalized[i : i + sequence_length])
        y.append(data_normalized[i + sequence_length])

    train_size = int(len(y) * 0.67)
    test_size = len(y) - train_size

    trainX = Variable(torch.Tensor(np.array(x[0:train_size])))
    trainY = Variable(torch.Tensor(np.array(y[0:train_size])))
    testX = Variable(torch.Tensor(np.array(x[train_size : len(x)])))
    testY = Variable(torch.Tensor(np.array(y[train_size : len(y)])))

    return data, trainX, trainY, testX, testY, test_size, scaler
