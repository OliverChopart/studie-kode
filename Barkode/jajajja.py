import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

""""" 95% PROCENT KONFIDENS
# Eksempel: dine 999 bootstrap-gennemsnit
np.random.seed(42)
original_data = np.random.normal(loc=1560, scale=467, size=113)
bootstrap_means = [np.random.choice(original_data, size=len(original_data), replace=True).mean()
                    for _ in range(999)]

# Beregninger
mean = np.mean(bootstrap_means)
se = np.std(bootstrap_means)

# Tilføjede linjer: Beregning af 95% konfidensinterval
ci_lower = np.percentile(bootstrap_means, 2.5)
ci_upper = np.percentile(bootstrap_means, 97.5)

# Plot
plt.figure(figsize=(10, 6))
sns.histplot(bootstrap_means, kde=True, bins=30, color='skyblue')
plt.axvline(mean, color='blue', linestyle='--', label=f'Gns: {mean:.1f} kr')
plt.axvline(mean + se, color='green', linestyle=':', label=f'+1 SE ({se:.1f})')
plt.axvline(mean - se, color='green', linestyle=':', label='-1 SE')
plt.axvline(ci_lower, color='red', linestyle='--', label=f'95% CI: [{ci_lower:.1f}, {ci_upper:.1f}]')
plt.axvline(ci_upper, color='red', linestyle='--')

plt.title("Bootstrap-fordeling af gennemsnitlige betalingsvilligheder")
plt.xlabel("Gennemsnitligt prisbud (kr)")
plt.ylabel("Antal forekomster")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
"""


# Eksempel: dine 999 bootstrap-gennemsnit
np.random.seed(42)
original_data = np.random.normal(loc=1560, scale=467, size=113)
bootstrap_means = [np.random.choice(original_data, size=len(original_data), replace=True).mean()
                    for _ in range(999)]

# Beregninger
mean = np.mean(bootstrap_means)
se = np.std(bootstrap_means)

# Beregning af 95% konfidensinterval
ci_lower_95 = np.percentile(bootstrap_means, 2.5)
ci_upper_95 = np.percentile(bootstrap_means, 97.5)

# Beregning af 80% konfidensinterval
ci_lower_80 = np.percentile(bootstrap_means, 10)
ci_upper_80 = np.percentile(bootstrap_means, 90)

# Plot
plt.figure(figsize=(10, 6))
sns.histplot(bootstrap_means, kde=True, bins=30, color='skyblue')
plt.axvline(mean, color='blue', linestyle='--', label=f'Gns: {mean:.1f} kr')
plt.axvline(mean + se, color='green', linestyle=':', label=f'+1 SE ({se:.1f})')
plt.axvline(mean - se, color='green', linestyle=':', label='-1 SE')
plt.axvline(ci_lower_95, color='red', linestyle='--', label=f'95% CI: [{ci_lower_95:.1f}, {ci_upper_95:.1f}]')
plt.axvline(ci_upper_95, color='red', linestyle='--')
plt.axvline(ci_lower_80, color='orange', linestyle='--', label=f'80% CI: [{ci_lower_80:.1f}, {ci_upper_80:.1f}]')
plt.axvline(ci_upper_80, color='orange', linestyle='--')

plt.title("Bootstrap-fordeling af gennemsnitlige betalingsvilligheder")
plt.xlabel("Gennemsnitligt prisbud (kr)")
plt.ylabel("Antal forekomster")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
