import pandas as pd

def calculate_precision_recall(ground_truth_indices, predicted_indices, total_instances):
    # Convert indices to sets for efficient set operations
    ground_truth_set = set(ground_truth_indices)
    predicted_set = set(predicted_indices)

    # Calculate True Positives (TP) as the intersection of the two sets
    true_positives = len(ground_truth_set.intersection(predicted_set))

    # Calculate False Positives (FP) as those in predicted but not in ground truth
    false_positives = len(predicted_set.difference(ground_truth_set))

    # Calculate False Negatives (FN) as those in ground truth but not in predicted
    false_negatives = len(ground_truth_set.difference(predicted_set))

    # Precision is TP / (TP + FP)
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0

    # Recall is TP / (TP + FN)
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0

    return precision, recall

# Load the Excel file
df = pd.read_excel('Eval_on_video_frames.xlsx', sheet_name='Sheet1')
print(df)


# Assuming positive labels are indicated by 1 (adjust this as per your data)
ground_truth_events = df['Ground truth barplots'].dropna().tolist()
predicted_events = df['Resnet50_epoch1'].dropna().tolist()
p,r = calculate_precision_recall(ground_truth_events, predicted_events,175)
print(f"Precision:{p}, Recall:{r}")


