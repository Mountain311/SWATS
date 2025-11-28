import hashlib
from typing import Dict, Any

class AnonymizationService:
    def __init__(self, salt: str = "somesalt"):
        self.salt = salt

    def hash_student_id(self, student_id: str) -> str:
        return hashlib.sha256((student_id + self.salt).encode()).hexdigest()

    def anonymize_student(self, student_data: Dict[str, Any], hash_id: bool = True) -> Dict[str, Any]:
        """
        Returns a copy of student_data with:
        - student_id hashed (optional)
        - PII removed (username, email, etc.)
        """
        anonymized = student_data.copy()
        
        # Hash ID
        if hash_id and "student_id" in anonymized:
            anonymized["student_id"] = self.hash_student_id(anonymized["student_id"])
            
        # Remove PII
        pii_fields = ["username", "email", "first_name", "last_name"]
        for field in pii_fields:
            if field in anonymized:
                del anonymized[field]
                
        return anonymized
