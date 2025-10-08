def calculate_entropy(password: str) -> float:
    import math
    from collections import Counter

    if not password:
        return 0.0

    # Calculate the frequency of each character in the password
    frequency = Counter(password)
    length = len(password)

    # Calculate the entropy using the formula: H = -sum(p * log2(p))
    entropy = -sum((count / length) * math.log2(count / length) for count in frequency.values())
    
    return entropy

def assess_strength(entropy: float) -> str:
    if entropy < 28:
        return "Weak"
    elif 28 <= entropy < 40:
        return "Moderate"
    else:
        return "Strong"