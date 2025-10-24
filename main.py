# main.py (IMPROVED VERSION)
from data_loader import DataLoader
from csp_model import CSPTimetable

def find_schedulable_courses(loader, max_courses=30):
    """Find courses that actually have qualified instructors"""
    all_courses = loader.get_courses()
    
    # Filter courses with qualified instructors and sort by number of qualified instructors
    schedulable_courses = []
    for course in all_courses:
        qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
        if qualified:
            schedulable_courses.append((course, len(qualified)))
    
    # Sort by number of qualified instructors (descending) for better scheduling
    schedulable_courses.sort(key=lambda x: x[1], reverse=True)
    
    # Return just the course objects
    return [course for course, count in schedulable_courses[:max_courses]]

def main():
    print("Welcome to the Automated Timetable Generator!")
    print("This system will generate a timetable using Constraint Satisfaction Problem (CSP) techniques.")
    
    # Load data
    loader = DataLoader()
    loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
    
    # Find schedulable courses
    schedulable_courses = find_schedulable_courses(loader, max_courses=50)
    print(f"\nSchedulable courses found: {len(schedulable_courses)}")
    
    if not schedulable_courses:
        print("No courses with qualified instructors found!")
        return
    
    # Show courses with most qualified instructors first
    print("\nTop courses (by number of qualified instructors):")
    for course in schedulable_courses[:10]:
        qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
        print(f"  {course.course_id}: {len(qualified)} qualified instructors")
    
    try:
        num_courses = int(input(f"\nHow many courses would you like to schedule? (1-{len(schedulable_courses)} recommended): "))
        num_courses = min(max(num_courses, 1), len(schedulable_courses))
    except:
        num_courses = 15
        print(f"Using default: {num_courses} courses")
    
    selected_courses = schedulable_courses[:num_courses]
    
    print(f"\nSelected {num_courses} courses with the most qualified instructors:")
    for course in selected_courses:
        qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
        print(f"  {course.course_id}: {len(qualified)} qualified instructors")
    
    # Create and run solver
    solver = CSPTimetable(
        courses=selected_courses,
        instructors=loader.get_instructors(),
        rooms=loader.get_rooms(),
        timeslots=loader.get_timeslots()
    )
    
    print(f"\nGenerating timetable for {num_courses} courses...")
    success = solver.solve_with_distribution(timeout_seconds=60)
    
    if success:
        print("\n🎉 Timetable generated successfully!")
        
        # Show day distribution
        day_distribution = {}
        for assignment in solver.assignments.values():
            day = assignment[0].day
            day_distribution[day] = day_distribution.get(day, 0) + 1
        
        print(f"\nDay Distribution:")
        for day in ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday']:
            count = day_distribution.get(day, 0)
            print(f"  {day}: {count} classes")
            
        solver.print_solution()
    else:
        print(f"\n⚠️  Partial solution: {len(solver.assignments)}/{num_courses} courses scheduled")
        if solver.assignments:
            # Show distribution of assigned classes
            day_distribution = {}
            for assignment in solver.assignments.values():
                day = assignment[0].day
                day_distribution[day] = day_distribution.get(day, 0) + 1
            
            print(f"\nDay Distribution of assigned classes:")
            for day in ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday']:
                count = day_distribution.get(day, 0)
                print(f"  {day}: {count} classes")
                
            print("\nFirst 15 scheduled classes:")
            for var, assignment in list(solver.assignments.items())[:15]:
                timeslot, room, instructor = assignment
                print(f"  {var.course_id}: {timeslot.day} {timeslot.start_time} in {room.room_id} by {instructor.name}")

if __name__ == "__main__":
    main()