"""
Event Queue System for Risk Score Calculation
Provides ordering guarantees and prevents race conditions
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import threading
import uuid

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
    created_at: float = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = time.time()

class EventQueue:
    """Thread-safe event queue with ordering guarantees"""
    
    def __init__(self):
        self._queue: List[QueuedEvent] = []
        self._lock = threading.Lock()
        self._processing = False
        self._category_locks: Dict[str, threading.Lock] = {}
    
    def enqueue(self, event_data: dict) -> str:
        """Add event to queue with unique ID"""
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
            self._queue.append(queued_event)
            print(f"📥 Event {event_id} queued: {event_data['event_type']} for {event_data['category']}")
            return event_id
    
    def get_next_event(self) -> Optional[QueuedEvent]:
        """Get next pending event from queue"""
        with self._lock:
            for event in self._queue:
                if event.status == EventStatus.PENDING:
                    return event
            return None
    
    def mark_processing(self, event_id: str):
        """Mark event as being processed"""
        with self._lock:
            for event in self._queue:
                if event.id == event_id:
                    event.status = EventStatus.PROCESSING
                    break
    
    def mark_completed(self, event_id: str):
        """Mark event as completed"""
        with self._lock:
            for event in self._queue:
                if event.id == event_id:
                    event.status = EventStatus.COMPLETED
                    print(f"✅ Event {event_id} completed")
                    break
    
    def mark_failed(self, event_id: str, error: str = None):
        """Mark event as failed and retry if possible"""
        with self._lock:
            for event in self._queue:
                if event.id == event_id:
                    event.retry_count += 1
                    if event.retry_count < event.max_retries:
                        event.status = EventStatus.PENDING
                        print(f"🔄 Event {event_id} failed, retrying ({event.retry_count}/{event.max_retries}): {error}")
                    else:
                        event.status = EventStatus.FAILED
                        print(f"❌ Event {event_id} failed permanently: {error}")
                    break
    
    def get_category_lock(self, category: str) -> threading.Lock:
        """Get or create a lock for a specific category to ensure ordering"""
        if category not in self._category_locks:
            self._category_locks[category] = threading.Lock()
        return self._category_locks[category]
    
    def get_queue_status(self) -> dict:
        """Get current queue status"""
        with self._lock:
            status_counts = {}
            for event in self._queue:
                status = event.status.value
                status_counts[status] = status_counts.get(status, 0) + 1
            
            return {
                "total_events": len(self._queue),
                "status_counts": status_counts,
                "pending": status_counts.get("pending", 0),
                "processing": status_counts.get("processing", 0),
                "completed": status_counts.get("completed", 0),
                "failed": status_counts.get("failed", 0)
            }
    
    def cleanup_old_events(self, max_age_seconds: int = 3600):
        """Remove old completed events to prevent memory leaks"""
        current_time = time.time()
        with self._lock:
            self._queue = [
                event for event in self._queue 
                if event.status != EventStatus.COMPLETED or 
                   (current_time - event.created_at) < max_age_seconds
            ]

class EventProcessor:
    """Processes events from the queue with ordering guarantees"""
    
    def __init__(self, queue: EventQueue, score_service_callback):
        self.queue = queue
        self.score_service_callback = score_service_callback
        self._running = False
        self._processor_thread = None
    
    def start(self):
        """Start the event processor"""
        if not self._running:
            self._running = True
            self._processor_thread = threading.Thread(target=self._process_events, daemon=True)
            self._processor_thread.start()
            print("🚀 Event processor started")
    
    def stop(self):
        """Stop the event processor"""
        self._running = False
        if self._processor_thread:
            self._processor_thread.join()
        print("🛑 Event processor stopped")
    
    def _process_events(self):
        """Main event processing loop"""
        while self._running:
            try:
                event = self.queue.get_next_event()
                if event:
                    self._process_single_event(event)
                else:
                    time.sleep(0.1)  # Small delay when no events
            except Exception as e:
                print(f"❌ Error in event processor: {e}")
                time.sleep(1)
    
    def _process_single_event(self, event: QueuedEvent):
        """Process a single event with category-level locking"""
        # Get category-specific lock to ensure ordering
        category_lock = self.queue.get_category_lock(event.category)
        
        with category_lock:
            try:
                # Mark as processing
                self.queue.mark_processing(event.id)
                
                # Process the event
                self.score_service_callback(event)
                
                # Mark as completed
                self.queue.mark_completed(event.id)
                
            except Exception as e:
                # Mark as failed and retry if possible
                self.queue.mark_failed(event.id, str(e))

# Global event queue instance
event_queue = EventQueue()
event_processor = None

def initialize_event_processor(score_service_callback):
    """Initialize the event processor with callback"""
    global event_processor
    event_processor = EventProcessor(event_queue, score_service_callback)
    event_processor.start()

def enqueue_event(event_data: dict) -> str:
    """Enqueue an event for processing"""
    return event_queue.enqueue(event_data)

def get_queue_status() -> dict:
    """Get current queue status"""
    return event_queue.get_queue_status()

def stop_event_processor():
    """Stop the event processor"""
    global event_processor
    if event_processor:
        event_processor.stop()
