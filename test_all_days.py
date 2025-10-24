# test_all_days.py
from data_loader import DataLoader
from csp_model import CSPTimetable

def test_course_schedulability():
    """Test if each course can be scheduled on at least one day"""
    loader = DataLoader()
    loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
    
    test_courses = loader.get_courses()[:10]
    print("=== COURSE SCHEDULABILITY ANALYSIS ===")
    
    for course in test_courses:
        print(f"\n--- {course.course_id}: {course.name} ---")
        
        qualified_instructors = [
            instr for instr in loader.get_instructors() 
            if course.course_id in instr.qualified_courses
        ]
        
        if "Lab" in course.type:
            suitable_rooms = [room for room in loader.get_rooms() if room.type == "Lab"]
        else:
            suitable_rooms = [room for room in loader.get_rooms() if room.type == "Lecture"]
        
        # Check each day for available combinations
        days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday']
        available_days = []
        
        for day in days:
            day_timeslots = [ts for ts in loader.get_timeslots() if ts.day == day]
            if not day_timeslots:
                continue
                
            # Check if any combination works for this day
            day_has_combinations = False
            for timeslot in day_timeslots[:1]:  # Check first timeslot of each day
                for room in suitable_rooms[:2]:  # Check first 2 rooms
                    for instructor in qualified_instructors:
                        # Extract unavailable day properly
                        unavailable_day = instructor.unavailable_day.replace("Not on", "").strip()
                        if timeslot.day.lower() != unavailable_day.lower():
                            day_has_combinations = True
                            available_days.append(day)
                            break
                    if day_has_combinations:
                        break
                if day_has_combinations:
                    break
        
        if available_days:
            print(f"  ✓ Can be scheduled on: {', '.join(set(available_days))}")
        else:
            print(f"  ✗ CANNOT be scheduled on any day!")
            
            # Show why
            print(f"    Qualified instructors: {[instr.name for instr in qualified_instructors]}")
            print(f"    Their unavailable days: {[instr.unavailable_day for instr in qualified_instructors]}")

def main():
    test_course_schedulability()

if __name__ == "__main__":
    main()