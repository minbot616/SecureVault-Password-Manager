import string
import secrets

class PasswordGenerator:
    UPPERCASE = string.ascii_uppercase
    LOWERCASE = string.ascii_lowercase
    DIGITS = string.digits
    SPECIAL = "!@#$%^&*()_+-=[]{}|;:,.<>?"

    @classmethod
    def generate(cls, length: int = 16, use_upper: bool = True, use_lower: bool = True, use_digits: bool = True, use_special: bool = True) -> str:
        if length < 4:
            length = 4
            
        pool = ""
        required_chars = []
        
        if use_upper:
            pool += cls.UPPERCASE
            required_chars.append(secrets.choice(cls.UPPERCASE))
        if use_lower:
            pool += cls.LOWERCASE
            required_chars.append(secrets.choice(cls.LOWERCASE))
        if use_digits:
            pool += cls.DIGITS
            required_chars.append(secrets.choice(cls.DIGITS))
        if use_special:
            pool += cls.SPECIAL
            required_chars.append(secrets.choice(cls.SPECIAL))
            
        if not pool:
            pool = cls.LOWERCASE + cls.DIGITS
            required_chars.append(secrets.choice(cls.LOWERCASE))
            required_chars.append(secrets.choice(cls.DIGITS))
            
        remaining_len = length - len(required_chars)
        password_chars = required_chars + [secrets.choice(pool) for _ in range(remaining_len)]
        
        # Shuffle to distribute guaranteed characters randomly
        secrets.SystemRandom().shuffle(password_chars)
        
        return "".join(password_chars)

    @staticmethod
    def analyze_strength(password: str) -> tuple:
        if not password:
            return 0, "Empty", "#EF4444", ["Enter a password."]
            
        score = 0
        feedback = []
        
        length = len(password)
        if length < 8:
            feedback.append("Password must be at least 8 characters long.")
            return 0, "Too Short (Weak)", "#EF4444", feedback
        elif length >= 14:
            score += 2
        elif length >= 10:
            score += 1
            
        has_upper = any(c in string.ascii_uppercase for c in password)
        has_lower = any(c in string.ascii_lowercase for c in password)
        has_digit = any(c in string.digits for c in password)
        has_special = any(c in PasswordGenerator.SPECIAL or c in string.punctuation for c in password)
        
        if has_upper:
            score += 1
        else:
            feedback.append("Add uppercase letters.")
            
        if has_lower:
            score += 1
        else:
            feedback.append("Add lowercase letters.")
            
        if has_digit:
            score += 1
        else:
            feedback.append("Add numbers.")
            
        if has_special:
            score += 1
        else:
            feedback.append("Add symbols (e.g. !@#$%).")
            
        if score <= 2:
            return 0, "Weak", "#EF4444", feedback
        elif score == 3:
            return 1, "Fair", "#F59E0B", feedback
        elif score == 4:
            return 2, "Good", "#EAB308", feedback
        elif score == 5:
            return 3, "Strong", "#10B981", feedback
        else:
            return 4, "Excellent", "#059669", feedback
