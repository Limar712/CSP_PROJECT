# app.py
from flask import Flask, render_template, request, jsonify
from data_loader import DataLoader
from csp_model import CSPTimetable
import os

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/all_courses')
def api_all_courses():
    """Get all available courses with details"""
    try:
        loader = DataLoader()
        loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
        
        all_courses = loader.get_courses()
        courses_data = []
        
        for course in all_courses:
            qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
            courses_data.append({
                'id': course.course_id,
                'name': course.name,
                'type': course.type,
                'credits': course.credits,
                'qualified_instructors': len(qualified),
                'instructors': [instr.name for instr in qualified[:3]]  # أول 3 مدرسين فقط
            })
        
        # Sort by course ID for better organization
        courses_data.sort(key=lambda x: x['id'])
        
        return jsonify({
            'success': True,
            'count': len(courses_data),
            'courses': courses_data
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/generate', methods=['POST'])
def generate_timetable():
    try:
        # Get selected course IDs from form
        selected_course_ids = request.form.getlist('selected_courses')
        
        if not selected_course_ids:
            return render_template('error.html', error="Please select at least one course")
        
        loader = DataLoader()
        loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
        
        # Get course objects from the selected IDs
        all_courses = loader.get_courses()
        selected_courses = []
        for course_id in selected_course_ids:
            course = next((c for c in all_courses if c.course_id == course_id), None)
            if course:
                selected_courses.append(course)
        
        if not selected_courses:
            return render_template('error.html', error="No valid courses selected")
        
        print(f"🎯 Generating timetable for {len(selected_courses)} selected courses:")
        for course in selected_courses:
            qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
            print(f"   - {course.course_id}: {len(qualified)} qualified instructors")
        
        # Create and run solver
        solver = CSPTimetable(
            courses=selected_courses,
            instructors=loader.get_instructors(),
            rooms=loader.get_rooms(),
            timeslots=loader.get_timeslots()
        )
        
        success = solver.solve_with_distribution(timeout_seconds=30)
        
        if success:
            timetable_data = {}
            day_distribution = {}
            
            for variable, assignment in solver.assignments.items():
                timeslot, room, instructor = assignment
                day = timeslot.day
                time_key = f"{timeslot.start_time} - {timeslot.end_time}"
                
                if day not in timetable_data:
                    timetable_data[day] = {}
                    day_distribution[day] = 0
                
                if time_key not in timetable_data[day]:
                    timetable_data[day][time_key] = []
                
                timetable_data[day][time_key].append({
                    'course': variable.course_id,
                    'room': room.room_id,
                    'instructor': instructor.name
                })
                day_distribution[day] += 1
            
            return render_template('result.html',
                                 success=True,
                                 num_assigned=len(solver.assignments),
                                 num_total=len(selected_courses),
                                 timetable_data=timetable_data,
                                 day_distribution=day_distribution,
                                 courses_count=len(selected_courses),
                                 selected_courses=[c.course_id for c in selected_courses])
        else:
            return render_template('result.html',
                                 success=False,
                                 num_assigned=len(solver.assignments),
                                 num_total=len(selected_courses),
                                 courses_count=len(selected_courses),
                                 selected_courses=[c.course_id for c in selected_courses])
    
    except Exception as e:
        return render_template('error.html', error=str(e))

@app.route('/api/status')
def api_status():
    """API endpoint to check system status"""
    try:
        loader = DataLoader()
        loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
        
        all_courses = loader.get_courses()
        schedulable_courses = []
        for course in all_courses:
            qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
            if qualified:
                schedulable_courses.append(course)
        
        return jsonify({
            'success': True,
            'data_loaded': True,
            'courses_count': len(loader.get_courses()),
            'instructors_count': len(loader.get_instructors()),
            'rooms_count': len(loader.get_rooms()),
            'timeslots_count': len(loader.get_timeslots()),
            'schedulable_courses': len(schedulable_courses)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    # Create templates folder if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
        print("✓ Created templates folder")
    
    # Check for required template files
    required_templates = ['index.html', 'result.html', 'error.html']
    for template in required_templates:
        template_path = os.path.join('templates', template)
        if not os.path.exists(template_path):
            print(f"⚠️ Warning: {template_path} not found")
    
    print("🚀 Starting Automated Timetable Generator...")
    print("📊 Available endpoints:")
    print("   http://localhost:5000/ (Main Interface)")
    print("   http://localhost:5000/api/courses (Courses API)")
    print("   http://localhost:5000/api/status (System Status)")
    print("\n⚡ Server is running...")
    
    app.run(debug=True, port=5000, host='0.0.0.0')