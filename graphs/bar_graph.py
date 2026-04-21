import matplotlib.pyplot as plt

# Data
diagnosis_types = ['Early Diagnosis', 'Late Diagnosis']
survival_rates = [90, 30]

# Create bar chart
plt.figure(figsize=(8, 6))
plt.bar(diagnosis_types, survival_rates, color='#0a6df2')

# Title and labels
plt.title('Diagnosis Type 5-year Survival Rate', fontsize=20)
plt.ylabel('Survival Rate (%)', fontsize=18)
plt.xticks(fontsize=18)
plt.yticks(fontsize=14)

# Display the plot
plt.show()

