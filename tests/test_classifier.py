"""
Unit tests for Machine Learning Ticket Category Classifier.
"""

import pytest
import pandas as pd
import tempfile
import os
from app.ticket_classifier import TicketClassifier


@pytest.fixture
def sample_training_df():
    return pd.DataFrame({
        "title": [
            "VPN connection error",
            "Laptop monitor screen flickering",
            "Outlook email crashing on launch",
            "Active Directory account locked",
            "Ransomware alert detected",
            "PostgreSQL database timeout",
            "VS Code extension install error",
            "Wi-Fi connection drops in room",
            "Docker license activation request",
            "SAP ERP license error"
        ],
        "description": [
            "GlobalProtect VPN disconnects every 5 mins",
            "Dell XPS monitor flickers on HDMI",
            "Microsoft Outlook opens and crashes",
            "Entered wrong password 3 times",
            "Defender flagged file encryptor",
            "App server cannot connect to port 5432",
            "Permission denied installing extension",
            "Laptops lose connection to Wi-Fi",
            "Need Docker Desktop license key",
            "SAP GUI displays error No valid license"
        ],
        "category": [
            "Network", "Hardware", "Email", "Account & Access",
            "Security", "Database", "Software", "Network",
            "Account & Access", "Software"
        ]
    })


def test_classifier_training(sample_training_df):
    with tempfile.TemporaryDirectory() as tmp_dir:
        classifier = TicketClassifier(model_dir=tmp_dir)
        metrics = classifier.train(sample_training_df)

        assert metrics["accuracy"] >= 0.0
        assert metrics["sample_count"] == 10
        assert classifier.is_trained is True


def test_classifier_prediction(sample_training_df):
    with tempfile.TemporaryDirectory() as tmp_dir:
        classifier = TicketClassifier(model_dir=tmp_dir)
        classifier.train(sample_training_df)

        category, confidence = classifier.predict("VPN access issue", "Cannot connect to company VPN server")
        assert isinstance(category, str)
        assert 0.0 <= confidence <= 1.0


def test_classifier_keyword_fallback():
    with tempfile.TemporaryDirectory() as tmp_dir:
        classifier = TicketClassifier(model_dir=tmp_dir)
        # Untrained classifier should fallback to keyword rules
        category, confidence = classifier.predict("GlobalProtect VPN dropping", "Network connection down")
        assert category == "Network"
        assert confidence > 0.5
