from ics import Calendar
from collections import defaultdict
import json
from datetime import datetime, timedelta, timezone

def parse_calendar(file_path):
    # file handling
    with open(file_path, 'r', encoding='utf-8') as f:
        file_content = f.read()
    
    c = Calendar(file_content)
    
    # input handling - define keywords for each activity here
    game_definitions = {
        "University Simulator 2025": ["CSCI", "Study", "Exam", "Assignment", "Lecture"],
        "Gym & Fitness": ["Gym", "Run", "Lift", "Workout"],
        "Counter-Strike 2": ["CS2", "Faceit", "Gaming"],
        "Work": ["Shift", "Work", "Meeting"],
        "Reality Transurfing": ["Read", "Transurfing", "Meditate"] 
    }

    # Data structure: { "Game Name": {"total": 0.0, "recent": 0.0} }
    stats = defaultdict(lambda: {"total": 0.0, "recent": 0.0})

    # "hours past 2 weeks" calculation
    now = datetime.now(timezone.utc)
    two_weeks_ago = now - timedelta(days=14)

    print(f"Analyzing {len(c.events)} events...")

    for event in c.events:
        title = event.name
        if not title: continue

        duration_hours = event.duration.total_seconds() / 3600
        
        # Check if event happened in the last 2 weeks
        is_recent = event.begin > two_weeks_ago

        assigned = False
        for game, keywords in game_definitions.items():
            if any(keyword.lower() in title.lower() for keyword in keywords):
                stats[game]["total"] += duration_hours
                if is_recent:
                    stats[game]["recent"] += duration_hours
                assigned = True
                break
        
        # ignoring "Uncategorized" for the JSON to keep the UI clean
        # add an 'else' block here.

    return stats

# Run & Export
try:
    data = parse_calendar('calendar.ics')
    
    # Convert to a list for easier JSON handling in Frontend
    # Format: [ {name: "Game", total_hours: 100, recent_hours: 10}, ... ]
    json_output = []
    for game, info in data.items():
        json_output.append({
            "game_name": game,
            "total_hours": round(info["total"], 1),
            "recent_hours": round(info["recent"], 1)
        })

    # Sort by recent activity (just like Steam library sorts by 'Recent')
    json_output.sort(key=lambda x: x['recent_hours'], reverse=True)

    # Dump to file
    with open('steam_data.json', 'w') as f:
        json.dump(json_output, f, indent=4)
        
    print("SUCCESS: Data exported to 'steam_data.json'")
    print(json.dumps(json_output, indent=4)) # Print to verify

except FileNotFoundError:
    print("Error: calendar.ics not found.")