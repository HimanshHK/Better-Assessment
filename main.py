import sys
from alarm_manager import AlarmManager

def main():
    print("====================================================")
    print("   CLI ALARM SYSTEM   ")
    print("====================================================")
    print("Available Commands:")
    print("  set HH:MM [once/daily] - Provision a modern background alarm")
    print("  list                   - View contextual thread metadata tables")
    print("  snooze [id]            - Shift target timelines by +5 min steps")
    print("  dismiss [id]           - Cleanly recycle and delete workers from memory")
    print("  exit                   - Safely tear down active threads and exit")
    print("====================================================")
    
    manager = AlarmManager()

    while True:
        try:
            raw_input = input("> ").strip()
            if not raw_input:
                continue

            tokens = raw_input.split()
            command = tokens[0].lower()

            if command == "exit":
                print("SIGTERM invoked. Halting background loops safely. Goodbye!")
                sys.exit(0)
                
            elif command == "list":
                active = manager.get_active_alarms()
                if not active:
                    print("Status: No background tracking instances operational.")
                    continue
                
                # Format a highly professional scannable data grid layout 
                print(f"\n{'ALARM ID':<12} {'TIME':<8} {'FREQUENCY':<10} {'SNOOZED':<8} {'EXPECTED METADATA TRIGGER'}")
                print("-" * 75)
                for a in active:
                    trigger_display = a["target"].strftime('%Y-%m-%d %H:%M:%S')
                    print(f"{a['id']:<12} {a['time']:<8} {a['frequency']:<10} {a['snooze_count']:<8} {trigger_display}")
                print()
                    
            elif command == "set":
                if len(tokens) < 2 or len(tokens) > 3:
                    print("Syntax Error: Valid format requires: set HH:MM [once/daily]")
                    continue
                
                target_time = tokens[1]
                freq = tokens[2].lower() if len(tokens) == 3 else "once"
                
                try:
                    uid = manager.set_alarm(target_time, freq)
                    print(f"🛰️  [Thread Init]: Saved under tracking ID [{uid}] ({freq}).")
                except ValueError as err:
                    print(f"❌ Processing Fault: {err}")
                    
            elif command == "snooze":
                if len(tokens) != 2:
                    print("Syntax Error: Valid format requires: snooze [id]")
                    continue
                try:
                    target = manager.snooze_alarm(tokens[1])
                    print(f"💤 State Update: Alarm shifted. Next trigger cycle: {target.strftime('%H:%M:%S')}")
                except ValueError as err:
                    print(f"❌ Thread Mutation Denied: {err}")
                    
            elif command == "dismiss":
                if len(tokens) != 2:
                    print("Syntax Error: Valid format requires: dismiss [id]")
                    continue
                if manager.dismiss_alarm(tokens[1]):
                    print(f"🛑 [Thread Disposed]: Track ID [{tokens[1]}] destroyed and detached safely.")
                else:
                    print(f"❌ Index Refusal: Tracking signatures for ID [{tokens[1]}] do not exist.")
            else:
                print(f"⚠️ Command routing unrecognized: '{command}'. Refer to interface panel details.")
                
        except KeyboardInterrupt:
            print("\nSIGINT caught. Cleaning allocations, releasing locks, terminating software pipeline.")
            sys.exit(0)

if __name__ == "__main__":
    main()