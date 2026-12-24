"""Generate fresh synthetic partitions without touching the frozen release."""
from sklearn.model_selection import train_test_split
from ml.synthetic_generator import generate_synthetic_data


def partitions(n=50000):
    data = generate_synthetic_data(n, seed=42).drop_duplicates()
    if data.isna().any().any():
        raise ValueError("Missing simulation inputs")
    train, held = train_test_split(data, stratify=data.Diagnosis, test_size=.2, random_state=42)
    tune, test = train_test_split(held, stratify=held.Diagnosis, test_size=.5, random_state=42)
    return train, tune, test
