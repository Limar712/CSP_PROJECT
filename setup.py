
# setup.py
import os

def create_app_py():
    app_code = '''# app.py
from flask import Flask, render_template, request, jsonify
from data_loader import DataLoader
from csp_model import CSPTimetable
import os

app = Flask(__name__)

def get_schedulable_courses(loader, max_courses=50):
    """Get courses that have qualified instructors"""
    all_courses = loader.get_courses()
    
    schedulable_courses = []
    for course in all_courses:
        qualified = [instr for instr in loader.get_instructors() if course.course_id in instr.qualified_courses]
        if qualified:
            schedulable_courses.append((course, len(qualified)))
    
    schedulable_courses.sort(key=lambda x: x[1], reverse=True)
    return [course for course, count in schedulable_courses[:max_courses]]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_timetable():
    try:
        num_courses = int(request.form.get('num_courses', 20))
        
        loader = DataLoader()
        loader.load_all_data('Courses.csv', 'Instructor.csv', 'Rooms.csv', 'TimeSlots.csv')
        
        schedulable_courses = get_schedulable_courses(loader, max_courses=50)
        num_courses = min(num_courses, len(schedulable_courses))
        selected_courses = schedulable_courses[:num_courses]
        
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
                                 num_total=num_courses,
                                 timetable_data=timetable_data,
                                 day_distribution=day_distribution,
                                 courses_count=len(selected_courses))
        else:
            return render_template('result.html',
                                 success=False,
                                 num_assigned=len(solver.assignments),
                                 num_total=num_courses,
                                 courses_count=len(selected_courses))
    
    except Exception as e:
        return render_template('error.html', error=str(e))

if __name__ == '__main__':
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    app.run(debug=True, port=5000)
'''
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(app_code)
    print("✓ Created app.py")

def create_templates():
    """Create the templates folder and HTML files"""
    if not os.path.exists('templates'):
        os.makedirs('templates')
        print("✓ Created templates folder")
    
    # Create index.html
    index_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Automated Timetable Generator</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #34495e;
        }
        input[type="number"] {
            width: 100%;
            padding: 10px;
            border: 2px solid #bdc3c7;
            border-radius: 5px;
            font-size: 16px;
        }
        button {
            background-color: #3498db;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            width: 100%;
        }
        button:hover {
            background-color: #2980b9;
        }
        .info {
            background-color: #e8f4fc;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏫 Automated Timetable Generator</h1>
        
        <div class="info">
            <strong>System Info:</strong> This system uses Constraint Satisfaction Problem (CSP) techniques to generate optimal timetables automatically.
        </div>

        <form action="/generate" method="POST">
            <div class="form-group">
                <label for="num_courses">Number of Courses to Schedule:</label>
                <input type="number" id="num_courses" name="num_courses" value="20" min="1" max="50" required>
                <small>Recommended: 10-30 courses for best results</small>
            </div>
            
            <button type="submit">Generate Timetable</button>
        </form>
    </div>
</body>
</html>'''
    
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(index_html)
    print("✓ Created templates/index.html")

    # Create result.html
    result_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Timetable Result</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            margin-bottom: 10px;
        }
        .success {
            background-color: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            text-align: center;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
            border-left: 4px solid #3498db;
        }
        .day-section {
            margin-bottom: 30px;
            border: 1px solid #ddd;
            border-radius: 5px;
            overflow: hidden;
        }
        .day-header {
            background: #34495e;
            color: white;
            padding: 15px;
            font-size: 18px;
            font-weight: bold;
        }
        .timeslot {
            padding: 15px;
            border-bottom: 1px solid #eee;
        }
        .timeslot:last-child {
            border-bottom: none;
        }
        .time-header {
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        .class-item {
            background: #ecf0f1;
            padding: 10px;
            margin: 5px 0;
            border-radius: 3px;
            border-left: 3px solid #3498db;
        }
        .back-btn {
            display: inline-block;
            background: #7f8c8d;
            color: white;
            padding: 10px 20px;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 20px;
        }
        .back-btn:hover {
            background: #95a5a6;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📅 Generated Timetable</h1>
        
        {% if success %}
        <div class="success">
            <h2>✅ Timetable Generated Successfully!</h2>
            <p>All {{ num_assigned }} out of {{ num_total }} courses have been scheduled.</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Courses Scheduled</h3>
                <p style="font-size: 24px; margin: 0; color: #27ae60;">{{ num_assigned }}/{{ num_total }}</p>
            </div>
            <div class="stat-card">
                <h3>Success Rate</h3>
                <p style="font-size: 24px; margin: 0; color: #2980b9;">{{ (num_assigned/num_total*100)|round(1) }}%</p>
            </div>
        </div>

        <h2>Day Distribution</h2>
        <div class="stats">
            {% for day, count in day_distribution.items() %}
            <div class="stat-card">
                <h3>{{ day }}</h3>
                <p style="font-size: 24px; margin: 0; color: #e74c3c;">{{ count }} classes</p>
            </div>
            {% endfor %}
        </div>

        <h2>Detailed Schedule</h2>
        {% for day, timeslots in timetable_data.items() %}
        <div class="day-section">
            <div class="day-header">{{ day }}</div>
            {% for time, classes in timeslots.items() %}
            <div class="timeslot">
                <div class="time-header">⏰ {{ time }}</div>
                {% for class in classes %}
                <div class="class-item">
                    <strong>{{ class.course }}</strong> 
                    in <strong>{{ class.room }}</strong> 
                    by <em>{{ class.instructor }}</em>
                </div>
                {% endfor %}
            </div>
            {% endfor %}
        </div>
        {% endfor %}
        
        {% else %}
        <div class="error">
            <h2>⚠️ Partial Solution Generated</h2>
            <p>Only {{ num_assigned }} out of {{ num_total }} courses could be scheduled.</p>
        </div>
        {% endif %}
        
        <div style="text-align: center;">
            <a href="/" class="back-btn">← Generate New Timetable</a>
        </div>
    </div>
</body>
</html>'''
    
    with open('templates/result.html', 'w', encoding='utf-8') as f:
        f.write(result_html)
    print("✓ Created templates/result.html")

    # Create error.html
    error_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Error</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .back-btn {
            display: inline-block;
            background: #3498db;
            color: white;
            padding: 10px 20px;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>❌ Error</h1>
        <div class="error">
            <h2>Something went wrong!</h2>
            <p><strong>Error:</strong> {{ error }}</p>
        </div>
        <a href="/" class="back-btn">← Back to Home</a>
    </div>
</body>
</html>'''
    
    with open('templates/error.html', 'w', encoding='utf-8') as f:
        f.write(error_html)
    print("✓ Created templates/error.html")

def main():
    print("🚀 Setting up Phase 5: Web Interface...")
    print("=" * 50)
    
    create_app_py()
    create_templates()
    
    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\\nNext steps:")
    print("1. Install Flask: pip install flask")
    print("2. Run: python app.py")
    print("3. Open: http://localhost:5000")
    print("\\nYour project structure:")
    print("📁 your_project/")
    print("├── 📄 app.py (NEW)")
    print("├── 📄 csp_model.py")
    print("├── 📄 data_loader.py")
    print("├── 📄 Courses.csv")
    print("├── 📄 Instructor.csv")
    print("├── 📄 Rooms.csv")
    print("├── 📄 TimeSlots.csv")
    print("└── 📁 templates/")
    print("    ├── 📄 index.html")
    print("    ├── 📄 result.html")
    print("    └── 📄 error.html")

if __name__ == "__main__":
    main()