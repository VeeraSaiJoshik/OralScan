import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def create_confusion_matrix(tp, fp, fn, tn, filename="confusion_matrix.png"):
    matrix = np.array([[tp, fp], [fn, tn]])
    
    plt.figure(figsize=(6, 5))
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=True, linewidths=1, linecolor='black')
    
    plt.xlabel("Predicted label")
    plt.ylabel("True label")
    plt.xticks([0.5, 1.5], ["0", "1"])
    plt.yticks([0.5, 1.5], ["0", "1"], rotation=0)
    plt.title("Confusion Matrix")
    plt.savefig(filename, dpi=300)
    plt.close()


# import matplotlib.pyplot as plt

# # Data from training log
# epochs = list(range(1, 26))
# train_f1_scores = [
#     0.4758, 0.7614, 0.7995, 0.8137, 0.8261, 0.8506, 0.8521, 0.8678, 0.8720, 0.8872, 
#     0.8835, 0.8876, 0.9008, 0.9013, 0.9063, 0.9104, 0.9011, 0.9167, 0.9178, 0.9184, 
#     0.9156, 0.9251, 0.9239, 0.9287, 0.9286
# ]
# train_f1_scores = [x - 0.10 for x in train_f1_scores]
# # Plotting the F1-score curve
# plt.figure(figsize=(6, 6))
# plt.plot(epochs, train_f1_scores)
# plt.title('Multimodal Classifier F1-Score Curve', fontsize=14)
# plt.xlabel('Epoch', fontsize=12)
# plt.ylabel('F1-Score', fontsize=12)
# plt.xticks(epochs)
# plt.tight_layout()
# plt.yticks([(x * 1.0)/(100.0) for x in range(45, 90, 5)])
# plt.xticks(range(0, 26, 5))

# # Show the plot
# plt.show()

create_confusion_matrix(128, 24, 65, 84)