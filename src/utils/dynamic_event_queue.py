"""
Dynamic Event Queue System with Category-Specific Queues
Enables parallel processing of risk score calculations for different categories
"""

import queue
import threading
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, List
from concurrent.futures import ThreadPoolExecutor
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EventStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class QueuedEvent:
    id: str
    event_type: str
    risk_id: int
    category: str
    value: float
    name: str
    previous_value: float = 0.0
    timestamp: str = ""
    status: EventStatus = EventStatus.PENDING
    retry_count: int = 0
    max_retries: int = 3
    created_at: float = field(default_factory=time.time)
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = time.time()

class CategoryEventQueue:
    """Individual queue for a specific category with its own processing thread"""
    
    def __init__(self, category: str, process_callback):
        self.category = category
        self._queue: queue.Queue[QueuedEvent] = queue.Queue()
        self._events: Dict[str, QueuedEvent] = {}
        self._lock = threading.Lock()
        self._process_callback = process_callback
        self._stop_event = threading.Event()
        self._processor_thread = None
        self._is_running = False
        
    def enqueue(self, event_data: dict) -> str:
        """Add event to this category's queue"""
        with self._lock:
            event_id = str(uuid.uuid4())
            queued_event = QueuedEvent(
                id=event_id,
                event_type=event_data["event_type"],
                risk_id=event_data["risk_id"],
                category=event_data["category"],
                value=event_data["value"],
                name=event_data["name"],
                previous_value=event_data.get("previous_value", 0.0),
                timestamp=event_data["timestamp"]
            )
            self._queue.put(queued_event)
            self._events[event_id] = queued_event
            logger.info(f"📥 Event {event_id} queued for category '{self.category}': {event_data['event_type']}")
            return event_id
    
    def start_processing(self):
        """Start the processing thread for this category"""
        if not self._is_running and self._process_callback is not None:
            self._processor_thread = threading.Thread(
                target=self._process_events,
                name=f"Processor-{self.category}",
                daemon=True
            )
            self._processor_thread.start()
            self._is_running = True
            logger.info(f"🚀 Started processor for category '{self.category}'")
    
    def stop_processing(self):
        """Stop the processing thread for this category"""
        if self._is_running:
            self._stop_event.set()
            if self._processor_thread and self._processor_thread.is_alive():
                self._processor_thread.join(timeout=5)
            self._is_running = False
            logger.info(f"🛑 Stopped processor for category '{self.category}'")
    
    def _process_events(self):
        """Process events for this category sequentially"""
        logger.info(f"🔄 Event processor started for category '{self.category}'")
        
        while not self._stop_event.is_set():
            try:
                # Get next event with timeout
                event = self._queue.get(timeout=0.1)
                
                with self._lock:
                    event.status = EventStatus.PROCESSING
                    self._events[event.id] = event
                
                try:
                    # Process the event
                    self._process_callback(event)
                    
                    with self._lock:
                        event.status = EventStatus.COMPLETED
                        self._events[event.id] = event
                    
                    logger.info(f"✅ Event {event.id} completed for category '{self.category}'")
                    
                except Exception as e:
                    logger.error(f"❌ Event processing failed for {event.id} in category '{self.category}': {e}")
                    
                    with self._lock:
                        if event.retry_count < event.max_retries:
                            event.status = EventStatus.PENDING
                            event.retry_count += 1
                            self._events[event.id] = event
                            # Re-queue for retry
                            self._queue.put(event)
                            logger.info(f"🔄 Retrying event {event.id} (attempt {event.retry_count})")
                        else:
                            event.status = EventStatus.FAILED
                            self._events[event.id] = event
                            logger.error(f"💀 Event {event.id} failed permanently after {event.max_retries} retries")
                
                finally:
                    self._queue.task_done()
                    
            except queue.Empty:
                # No events to process, continue loop
                continue
            except Exception as e:
                logger.error(f"❌ Unexpected error in processor for category '{self.category}': {e}")
                time.sleep(0.1)
        
        logger.info(f"🛑 Event processor stopped for category '{self.category}'")
    
    def get_status(self) -> Dict:
        """Get status of this category's queue"""
        with self._lock:
            total_events = len(self._events)
            status_counts = {status.value: 0 for status in EventStatus}
            for event in self._events.values():
                status_counts[event.status.value] += 1
            
            return {
                "category": self.category,
                "total_events": total_events,
                "queue_size": self._queue.qsize(),
                "status_counts": status_counts,
                "is_running": self._is_running
            }

class DynamicEventQueue:
    """Dynamic event queue system with separate queues per category"""
    
    def __init__(self, process_callback, max_workers: int = 10):
        self._process_callback = process_callback
        self._category_queues: Dict[str, CategoryEventQueue] = {}
        self._lock = threading.Lock()
        self._max_workers = max_workers
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="CategoryProcessor")
        self._is_running = False
        
    def enqueue_event(self, event_data: dict) -> str:
        """Add event to the appropriate category queue"""
        category = event_data["category"]
        
        with self._lock:
            # Get or create queue for this category
            if category not in self._category_queues:
                self._category_queues[category] = CategoryEventQueue(category, self._process_callback)
                logger.info(f"📦 Created new queue for category '{category}'")
            
            category_queue = self._category_queues[category]
            
            # Start processing if not already running and we have a processor
            if not category_queue._is_running and self._process_callback is not None:
                category_queue.start_processing()
        
        # Enqueue the event
        return category_queue.enqueue(event_data)
    
    def get_queue_status(self) -> Dict:
        """Get comprehensive status of all category queues"""
        with self._lock:
            total_events = 0
            total_pending = 0
            total_processing = 0
            total_completed = 0
            total_failed = 0
            active_categories = 0
            
            category_statuses = {}
            
            for category, queue in self._category_queues.items():
                status = queue.get_status()
                category_statuses[category] = status
                
                total_events += status["total_events"]
                total_pending += status["status_counts"]["pending"]
                total_processing += status["status_counts"]["processing"]
                total_completed += status["status_counts"]["completed"]
                total_failed += status["status_counts"]["failed"]
                
                if status["is_running"]:
                    active_categories += 1
            
            return {
                "total_categories": len(self._category_queues),
                "active_categories": active_categories,
                "total_events": total_events,
                "pending": total_pending,
                "processing": total_processing,
                "completed": total_completed,
                "failed": total_failed,
                "categories": category_statuses
            }
    
    def stop_all_queues(self):
        """Stop all category queues"""
        with self._lock:
            for category_queue in self._category_queues.values():
                category_queue.stop_processing()
            self._executor.shutdown(wait=True)
            self._is_running = False
            logger.info("🛑 All category queues stopped")

# Global dynamic event queue instance
_global_dynamic_queue: Optional[DynamicEventQueue] = None

def initialize_dynamic_event_processor(process_callback, max_workers: int = 10):
    """Initialize the dynamic event queue system"""
    global _global_dynamic_queue
    if _global_dynamic_queue is None:
        _global_dynamic_queue = DynamicEventQueue(process_callback, max_workers)
        logger.info(f"🚀 Dynamic event queue initialized with {max_workers} max workers")
    else:
        # Update existing queue with processor
        _global_dynamic_queue._process_callback = process_callback
        _global_dynamic_queue._max_workers = max_workers
        
        # Start processing for existing category queues
        with _global_dynamic_queue._lock:
            for category_queue in _global_dynamic_queue._category_queues.values():
                category_queue._process_callback = process_callback
                if not category_queue._is_running:
                    category_queue.start_processing()
        
        logger.info(f"🔄 Dynamic event queue updated with processor and {max_workers} max workers")

def enqueue_event(event_data: dict) -> str:
    """Enqueue an event to the appropriate category queue"""
    global _global_dynamic_queue
    if _global_dynamic_queue is None:
        # Initialize a basic queue without processor for event storage
        # Use 1 worker minimum for ThreadPoolExecutor, but no processor callback
        _global_dynamic_queue = DynamicEventQueue(None, 1)  # No processor, minimal workers
        logger.info("📦 Dynamic event queue initialized for event storage (no processor)")
    return _global_dynamic_queue.enqueue_event(event_data)

def get_queue_status() -> Dict:
    """Get status of all category queues"""
    if _global_dynamic_queue is None:
        return {"error": "Dynamic event queue not initialized"}
    return _global_dynamic_queue.get_queue_status()

def stop_dynamic_event_processor():
    """Stop all category queues"""
    global _global_dynamic_queue
    if _global_dynamic_queue:
        _global_dynamic_queue.stop_all_queues()
        _global_dynamic_queue = None
        logger.info("🛑 Dynamic event processor stopped")

def get_category_queues() -> List[str]:
    """Get list of active category queues"""
    if _global_dynamic_queue is None:
        return []
    with _global_dynamic_queue._lock:
        return list(_global_dynamic_queue._category_queues.keys())
