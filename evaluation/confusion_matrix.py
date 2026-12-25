from sklearn.metrics import confusion_matrix


def build_confusion_matrix(y_true: list[str], y_pred: list[str], labels: list[str]) -> list[list[int]]:
    return confusion_matrix(y_true, y_pred, labels=labels).tolist()
