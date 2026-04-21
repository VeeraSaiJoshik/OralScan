import matplotlib.pyplot as plt

# Data for bar chart
diagnosis_types = ['Early Diagnosis', 'Late Diagnosis']
survival_rates = [90, 30]

# Create bar chart
plt.figure(figsize=(8, 6))
plt.bar(diagnosis_types, survival_rates, color='#0a6df2')

# Title and labels
plt.title('Diagnosis Type 5-year Survival Rate', fontsize=20)
plt.ylabel('Survival Rate (%)', fontsize=16)
plt.xlabel('Diagnosis Type', fontsize=16)
plt.xticks(fontsize=16)
plt.yticks(fontsize=14)

# Display the bar chart
plt.show()

# Data for pie chart
frequency_rates = [30, 70]
colors = ['green', 'red']

# Create pie chart
plt.figure(figsize=(8, 6))
plt.pie(frequency_rates, labels=diagnosis_types, colors=colors, autopct='%1.1f%%', startangle=140)
plt.title('Diagnosis Type Frequency Rate', fontsize=20)

# Display the pie chart
plt.show()

