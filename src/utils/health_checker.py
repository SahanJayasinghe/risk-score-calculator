"""
Health Checker for Service Dependencies
Ensures the risk service only starts when the score service is available
"""

import requests
import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class HealthChecker:
    """Health checker for service dependencies"""
    
    def __init__(self, score_service_url: str = "http://localhost:8001", max_retries: int = 30, retry_delay: float = 1.0):
        self.score_service_url = score_service_url
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.is_healthy = False
    
    def check_score_service_health(self) -> bool:
        """Check if score service is healthy"""
        try:
            response = requests.get(f"{self.score_service_url}/", timeout=5)
            if response.status_code == 200:
                logger.info("SUCCESS: Score service is healthy")
                return True
            else:
                logger.warning(f"WARNING: Score service returned status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.warning(f"WARNING: Score service health check failed: {e}")
            return False
    
    def wait_for_score_service(self) -> bool:
        """Wait for score service to become available"""
        logger.info(f"Waiting for score service at {self.score_service_url}...")
        
        for attempt in range(1, self.max_retries + 1):
            logger.info(f"   Attempt {attempt}/{self.max_retries}")
            
            if self.check_score_service_health():
                self.is_healthy = True
                logger.info("SUCCESS: Score service is now available!")
                return True
            
            if attempt < self.max_retries:
                logger.info(f"   Retrying in {self.retry_delay} seconds...")
                time.sleep(self.retry_delay)
        
        logger.error(f"ERROR: Score service failed to start within {self.max_retries} attempts")
        return False
    
    def verify_score_service_health(self) -> bool:
        """Verify score service is still healthy (for ongoing checks)"""
        if not self.is_healthy:
            return False
        
        try:
            response = requests.get(f"{self.score_service_url}/", timeout=2)
            if response.status_code == 200:
                return True
            else:
                logger.warning(f"WARNING: Score service health check failed: status {response.status_code}")
                self.is_healthy = False
                return False
        except requests.exceptions.RequestException as e:
            logger.warning(f"WARNING: Score service health check failed: {e}")
            self.is_healthy = False
            return False

# Global health checker instance
_health_checker: Optional[HealthChecker] = None

def initialize_health_checker(score_service_url: str = "http://localhost:8001") -> bool:
    """Initialize health checker and wait for score service"""
    global _health_checker
    _health_checker = HealthChecker(score_service_url)
    return _health_checker.wait_for_score_service()

def check_score_service_health() -> bool:
    """Check if score service is currently healthy"""
    global _health_checker
    if _health_checker is None:
        return False
    return _health_checker.verify_score_service_health()

def is_score_service_available() -> bool:
    """Check if score service is available (for request validation)"""
    global _health_checker
    if _health_checker is None:
        return False
    return _health_checker.is_healthy
