import matplotlib.pyplot as plt

def plot_feature_importance(model, features):
    importance = model.feature_importances_
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(features, importance)
    ax.set_xlabel("Importance")
    ax.set_ylabel("Feature")
    ax.set_title("AI Model Feature Importance")
    fig.tight_layout()
    return fig
