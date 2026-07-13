import threading
import time
import uuid
from datetime import datetime, timedelta
from typing import List, Dict

class AlarmManager:
    def __init__(self):
        self.alarms: List[Dict[str, any]] = []
        self._lock = threading.Lock()
        self._cancellation_events: Dict[str, threading.Event] = {}

    def set_alarm(self, time_str: str, frequency: str = "once") -> str:
        now = datetime.now()
        try:
            parsed_time = datetime.strptime(time_str, "%H:%M")
            target_time = now.replace(
                hour=parsed_time.hour, 
                minute=parsed_time.minute, 
                second=0, 
                microsecond=0
            )
            if target_time <= now:
                target_time += timedelta(days=1)
                
        except ValueError:
            raise ValueError("Invalid time format. Please use 24-hour clock syntax (HH:MM).")

        if frequency not in ["once", "daily"]:
            raise ValueError("Invalid frequency mode. Supported parameters: 'once', 'daily'.")

        alarm_id = str(uuid.uuid4())[:8]
        cancel_event = threading.Event()

        with self._lock:
            self.alarms.append({
                "id": alarm_id,
                "time": time_str,
                "target": target_time,
                "frequency": frequency,
                "snooze_count": 0,
                "state": "pending"  # Track state: pending, triggered, or snoozed
            })
            self._cancellation_events[alarm_id] = cancel_event

        worker = threading.Thread(
            target=self._monitor_alarm,
            args=(alarm_id, target_time, time_str, frequency, cancel_event),
            daemon=True
        )
        worker.start()
        return alarm_id

    def _monitor_alarm(self, alarm_id: str, target_time: datetime, time_str: str, frequency: str, cancel_event: threading.Event) -> None:
        while datetime.now() < target_time:
            if cancel_event.is_set():
                return
            time.sleep(1)

        # Update state to triggered so the system knows it's currently ringing
        with self._lock:
            for a in self.alarms:
                if a["id"] == alarm_id:
                    a["state"] = "triggered"

        print(f"\n\n⏰ [ALARM TRIGGERED]: It is {time_str} (ID: {alarm_id}) ⏰")
        print("Commands: 'snooze <id>' (+5 min) | 'dismiss <id>'\n> ", end="")

        if frequency == "daily":
            next_target = target_time + timedelta(days=1)
            with self._lock:
                for a in self.alarms:
                    if a["id"] == alarm_id:
                        a["target"] = next_target
                        a["snooze_count"] = 0
                        a["state"] = "pending"
            
            worker = threading.Thread(
                target=self._monitor_alarm,
                args=(alarm_id, next_target, time_str, frequency, cancel_event),
                daemon=True
            )
            worker.start()
        # NOTICE: We removed the auto-delete for "once" alarms here. 
        # It stays active in memory until the user interacts with it!

    def snooze_alarm(self, alarm_id: str, offset_minutes: int = 5) -> datetime:
        with self._lock:
            for alarm in self.alarms:
                if alarm["id"] == alarm_id:
                    if alarm_id in self._cancellation_events:
                        self._cancellation_events[alarm_id].set()

                    new_target = datetime.now() + timedelta(minutes=offset_minutes)
                    alarm["target"] = new_target
                    alarm["snooze_count"] += 1
                    alarm["state"] = "snoozed"
                    
                    new_event = threading.Event()
                    self._cancellation_events[alarm_id] = new_event
                    
                    worker = threading.Thread(
                        target=self._monitor_alarm,
                        args=(alarm_id, new_target, alarm["time"], alarm["frequency"], new_event),
                        daemon=True
                    )
                    worker.start()
                    return new_target
            raise ValueError(f"No active alarm tracking mapped to ID: {alarm_id}")

    def dismiss_alarm(self, alarm_id: str) -> bool:
        with self._lock:
            if alarm_id in self._cancellation_events:
                self._cancellation_events[alarm_id].set()
                del self._cancellation_events[alarm_id]
            
            initial_len = len(self.alarms)
            self.alarms = [a for a in self.alarms if a["id"] != alarm_id]
            return len(self.alarms) < initial_len

    def get_active_alarms(self) -> List[Dict[str, any]]:
        with self._lock:
            return [dict(a) for a in self.alarms]