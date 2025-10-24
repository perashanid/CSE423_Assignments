"""
Task 1: House with Rainfall
OpenGL application showing a house with animated rainfall and day/night transitions
"""

# ============================================================================
# IMPORTS
# ============================================================================
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math

# ============================================================================
# CONSTANTS AND CONFIGURATION
# ============================================================================

# Window dimensions
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Colors
DAY_COLOR = [0.53, 0.81, 0.92]      # Light blue
NIGHT_COLOR = [0.05, 0.05, 0.15]    # Dark blue
WALL_COLOR = [0.95, 0.90, 0.75]     # Beige/cream - always visible
WALL_OUTLINE = [0.3, 0.3, 0.3]      # Dark gray outline
ROOF_COLOR = [0.6, 0.2, 0.2]        # Dark red
DOOR_COLOR = [0.2, 0.1, 0.05]       # Very dark brown
WINDOW_COLOR = [1.0, 0.95, 0.4]     # Bright yellow
RAIN_COLOR = [0.4, 0.5, 0.7]        # Darker blue-gray for better visibility
GREEN = [0.2, 0.8, 0.2]
DARK_GREEN = [0.1, 0.5, 0.1]
TREE_BROWN = [0.4, 0.25, 0.1]
SUN_YELLOW = [1.0, 0.9, 0.2]
MOON_WHITE = [0.9, 0.9, 0.95]

# Animation speeds
RAIN_SPEED = 0.5
WIND_CHANGE_RATE = 0.005
BACKGROUND_TRANSITION_SPEED = 0.3
MAX_WIND_ANGLE = 0.05  # Maximum realistic wind bend (subtle angle)

# Number of raindrops
NUM_RAINDROPS = 100

# ============================================================================
# DATA STRUCTURES
# ============================================================================

class Raindrop:
    """Represents a single raindrop with position and properties"""
    def __init__(self):
        self.x = random.uniform(-1.0, 1.0)
        self.y = random.uniform(0.5, 1.5)
        self.speed = RAIN_SPEED + random.uniform(-0.1, 0.1)
        self.length = 0.05

# ============================================================================
# GLOBAL STATE
# ============================================================================

# Application state
app_state = {
    'last_time': time.time()
}

# Rain state
rain_state = {
    'drops': [],
    'wind_offset': 0.0
}

# Background state
background_state = {
    'current_color': NIGHT_COLOR.copy(),
    'target_color': NIGHT_COLOR.copy(),
    'transition_speed': BACKGROUND_TRANSITION_SPEED
}

# House geometry
house_vertices = {
    'walls': [
        (-0.4, -0.6), (0.4, -0.6),  # Bottom
        (0.4, -0.6), (0.4, 0.0),    # Right
        (0.4, 0.0), (-0.4, 0.0),    # Top
        (-0.4, 0.0), (-0.4, -0.6)   # Left
    ],
    'roof': [
        (-0.5, 0.0), (0.5, 0.0), (0.0, 0.4)
    ],
    'door': [
        (-0.1, -0.6), (0.1, -0.6), (0.1, -0.3), (-0.1, -0.3)
    ],
    'windows': [
        # Left window
        [(-0.3, -0.2), (-0.15, -0.2), (-0.15, -0.05), (-0.3, -0.05)],
        # Right window
        [(0.15, -0.2), (0.3, -0.2), (0.3, -0.05), (0.15, -0.05)]
    ]
}

# ============================================================================
# BACKGROUND ELEMENTS (TREES, SUN, MOON)
# ============================================================================

def draw_sun():
    """Draw the sun as a circle using triangles"""
    glColor3f(*SUN_YELLOW)
    center_x, center_y = 0.7, 0.7
    radius = 0.15
    num_segments = 30
    
    glBegin(GL_TRIANGLES)
    for i in range(num_segments):
        angle1 = 2.0 * 3.14159 * i / num_segments
        angle2 = 2.0 * 3.14159 * (i + 1) / num_segments
        
        x1 = center_x + radius * math.cos(angle1)
        y1 = center_y + radius * math.sin(angle1)
        x2 = center_x + radius * math.cos(angle2)
        y2 = center_y + radius * math.sin(angle2)
        
        glVertex2f(center_x, center_y)
        glVertex2f(x1, y1)
        glVertex2f(x2, y2)
    glEnd()

def draw_moon():
    """Draw the moon as a circle using triangles"""
    glColor3f(*MOON_WHITE)
    center_x, center_y = -0.7, 0.7
    radius = 0.12
    num_segments = 30
    
    glBegin(GL_TRIANGLES)
    for i in range(num_segments):
        angle1 = 2.0 * 3.14159 * i / num_segments
        angle2 = 2.0 * 3.14159 * (i + 1) / num_segments
        
        x1 = center_x + radius * math.cos(angle1)
        y1 = center_y + radius * math.sin(angle1)
        x2 = center_x + radius * math.cos(angle2)
        y2 = center_y + radius * math.sin(angle2)
        
        glVertex2f(center_x, center_y)
        glVertex2f(x1, y1)
        glVertex2f(x2, y2)
    glEnd()

def draw_tree(x, y, scale=1.0):
    """Draw a single tree with trunk and triangular foliage"""
    # Tree trunk
    glColor3f(*TREE_BROWN)
    trunk_width = 0.03 * scale
    trunk_height = 0.15 * scale
    glBegin(GL_TRIANGLES)
    glVertex2f(x - trunk_width, y)
    glVertex2f(x + trunk_width, y)
    glVertex2f(x + trunk_width, y + trunk_height)
    glVertex2f(x - trunk_width, y)
    glVertex2f(x + trunk_width, y + trunk_height)
    glVertex2f(x - trunk_width, y + trunk_height)
    glEnd()
    
    # Tree foliage (triangle)
    glColor3f(*GREEN)
    foliage_width = 0.1 * scale
    foliage_height = 0.2 * scale
    glBegin(GL_TRIANGLES)
    glVertex2f(x - foliage_width, y + trunk_height)
    glVertex2f(x + foliage_width, y + trunk_height)
    glVertex2f(x, y + trunk_height + foliage_height)
    glEnd()
    
    # Second layer of foliage
    glColor3f(*DARK_GREEN)
    glBegin(GL_TRIANGLES)
    glVertex2f(x - foliage_width * 0.7, y + trunk_height + foliage_height * 0.5)
    glVertex2f(x + foliage_width * 0.7, y + trunk_height + foliage_height * 0.5)
    glVertex2f(x, y + trunk_height + foliage_height * 1.3)
    glEnd()

def draw_trees():
    """Draw multiple trees in the background"""
    # Trees behind the house (left side)
    draw_tree(-0.8, -0.6, 0.8)
    draw_tree(-0.65, -0.6, 0.9)
    draw_tree(-0.5, -0.65, 0.7)
    
    # Trees behind the house (right side)
    draw_tree(0.5, -0.65, 0.75)
    draw_tree(0.65, -0.6, 0.85)
    draw_tree(0.8, -0.6, 0.8)

# ============================================================================
# HOUSE RENDERING
# ============================================================================

def draw_house():
    """Render the house structure using OpenGL primitives"""
    # Draw filled walls (background)
    glColor3f(*WALL_COLOR)
    glBegin(GL_TRIANGLES)
    # Wall as two triangles
    glVertex2f(-0.4, -0.6)
    glVertex2f(0.4, -0.6)
    glVertex2f(0.4, 0.0)
    glVertex2f(-0.4, -0.6)
    glVertex2f(0.4, 0.0)
    glVertex2f(-0.4, 0.0)
    glEnd()
    
    # Draw wall outline
    glColor3f(*WALL_OUTLINE)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(-0.4, -0.6)
    glVertex2f(0.4, -0.6)
    glVertex2f(0.4, 0.0)
    glVertex2f(-0.4, 0.0)
    glEnd()
    
    # Draw roof (filled triangle)
    glColor3f(*ROOF_COLOR)
    glBegin(GL_TRIANGLES)
    for vertex in house_vertices['roof']:
        glVertex2f(*vertex)
    glEnd()
    
    # Draw roof outline
    glColor3f(*WALL_OUTLINE)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    for vertex in house_vertices['roof']:
        glVertex2f(*vertex)
    glEnd()
    
    # Draw door (filled rectangle)
    glColor3f(*DOOR_COLOR)
    glBegin(GL_TRIANGLES)
    door = house_vertices['door']
    glVertex2f(*door[0])
    glVertex2f(*door[1])
    glVertex2f(*door[2])
    glVertex2f(*door[0])
    glVertex2f(*door[2])
    glVertex2f(*door[3])
    glEnd()
    
    # Draw door outline
    glColor3f(*WALL_OUTLINE)
    glLineWidth(1.5)
    glBegin(GL_LINE_LOOP)
    for vertex in door:
        glVertex2f(*vertex)
    glEnd()
    
    # Draw windows (filled rectangles)
    glColor3f(*WINDOW_COLOR)
    for window in house_vertices['windows']:
        glBegin(GL_TRIANGLES)
        glVertex2f(*window[0])
        glVertex2f(*window[1])
        glVertex2f(*window[2])
        glVertex2f(*window[0])
        glVertex2f(*window[2])
        glVertex2f(*window[3])
        glEnd()
        
        # Draw window outline and cross
        glColor3f(*WALL_OUTLINE)
        glLineWidth(1.5)
        glBegin(GL_LINE_LOOP)
        for vertex in window:
            glVertex2f(*vertex)
        glEnd()
        
        # Window cross
        glBegin(GL_LINES)
        # Vertical line
        mid_x = (window[0][0] + window[1][0]) / 2
        glVertex2f(mid_x, window[0][1])
        glVertex2f(mid_x, window[2][1])
        # Horizontal line
        mid_y = (window[0][1] + window[2][1]) / 2
        glVertex2f(window[0][0], mid_y)
        glVertex2f(window[1][0], mid_y)
        glEnd()
        
        glColor3f(*WINDOW_COLOR)  # Reset for next window

# ============================================================================
# RAIN SYSTEM
# ============================================================================

def init_rain(num_drops):
    """Initialize raindrop positions"""
    rain_state['drops'] = [Raindrop() for _ in range(num_drops)]

def update_rain(delta_time):
    """Update raindrop positions"""
    for drop in rain_state['drops']:
        # Update y position
        drop.y -= drop.speed * delta_time
        
        # Reset to top when reaching bottom
        if drop.y < -1.0:
            drop.y = 1.0
            drop.x = random.uniform(-1.0, 1.0)

def draw_rain():
    """Render raindrops as angled lines based on wind"""
    glColor3f(*RAIN_COLOR)
    glLineWidth(2.0)
    glBegin(GL_LINES)
    for drop in rain_state['drops']:
        wind_offset = rain_state['wind_offset']
        
        # Top of raindrop
        x_top = drop.x
        y_top = drop.y
        
        # Calculate bottom position maintaining exact drop length
        # Using Pythagorean theorem: if we want length L and horizontal offset H,
        # then vertical offset V = sqrt(L^2 - H^2)
        horizontal_offset = wind_offset
        drop_length_squared = drop.length * drop.length
        horizontal_squared = horizontal_offset * horizontal_offset
        
        # Ensure we don't exceed drop length
        if horizontal_squared < drop_length_squared:
            vertical_offset = math.sqrt(drop_length_squared - horizontal_squared)
        else:
            vertical_offset = drop.length
            horizontal_offset = 0
        
        x_bottom = drop.x + horizontal_offset
        y_bottom = drop.y - vertical_offset
        
        glVertex2f(x_top, y_top)
        glVertex2f(x_bottom, y_bottom)
    glEnd()

def adjust_wind(direction):
    """Modify wind offset gradually with realistic limits"""
    # Only adjust if we haven't reached the maximum bend
    new_offset = rain_state['wind_offset'] + (direction * WIND_CHANGE_RATE)
    
    # Clamp to realistic wind angle (about 30 degrees)
    rain_state['wind_offset'] = max(-MAX_WIND_ANGLE, min(MAX_WIND_ANGLE, new_offset))

# ============================================================================
# BACKGROUND CONTROLLER
# ============================================================================

def update_background(delta_time):
    """Interpolate background color toward target"""
    current = background_state['current_color']
    target = background_state['target_color']
    speed = background_state['transition_speed']
    
    for i in range(3):
        diff = target[i] - current[i]
        if abs(diff) > 0.001:
            current[i] += diff * speed * delta_time

def set_day_mode():
    """Set target to day color"""
    background_state['target_color'] = DAY_COLOR.copy()

def set_night_mode():
    """Set target to night color"""
    background_state['target_color'] = NIGHT_COLOR.copy()

def apply_background():
    """Apply current background color"""
    glClearColor(*background_state['current_color'], 1.0)

# ============================================================================
# INPUT HANDLING
# ============================================================================

def keyboard_handler(key, x, y):
    """Handle keyboard input"""
    # Day/night transitions
    if key == b'd' or key == b'D':
        set_day_mode()
    elif key == b'n' or key == b'N':
        set_night_mode()

def special_handler(key, x, y):
    """Handle special keys (arrow keys)"""
    # Wind control
    if key == GLUT_KEY_LEFT:
        adjust_wind(-1)
    elif key == GLUT_KEY_RIGHT:
        adjust_wind(1)

# ============================================================================
# MAIN APPLICATION CALLBACKS
# ============================================================================

def display():
    """Display callback - renders the scene"""
    apply_background()
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    # Determine if it's day or night based on target color
    is_day = background_state['target_color'] == DAY_COLOR
    
    # Draw sun or moon
    if is_day:
        draw_sun()
    else:
        draw_moon()
    
    # Draw background elements
    draw_trees()
    
    # Render house and rain
    draw_house()
    draw_rain()
    
    glutSwapBuffers()

def timer(value):
    """Timer callback for animations"""
    current_time = time.time()
    delta_time = current_time - app_state['last_time']
    app_state['last_time'] = current_time
    
    # Update animations
    update_rain(delta_time)
    update_background(delta_time)
    
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)  # ~60 FPS

# ============================================================================
# INITIALIZATION AND MAIN
# ============================================================================

def init():
    """Initialize application state"""
    # Initialize rain
    init_rain(NUM_RAINDROPS)
    
    # Set initial background to night
    background_state['current_color'] = NIGHT_COLOR.copy()
    background_state['target_color'] = NIGHT_COLOR.copy()
    
    # Set initial time
    app_state['last_time'] = time.time()
    
    # OpenGL settings
    glEnable(GL_LINE_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

def main():
    """Main entry point"""
    # Initialize GLUT
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 1: House with Rainfall")
    
    # Set up 2D orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    
    # Register callbacks
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard_handler)
    glutSpecialFunc(special_handler)
    glutTimerFunc(0, timer, 0)
    
    # Initialize
    init()
    
    # Print instructions
    print("=" * 60)
    print("Task 1: House with Rainfall - Controls")
    print("=" * 60)
    print("  LEFT/RIGHT Arrow: Control wind direction")
    print("  D: Switch to day mode")
    print("  N: Switch to night mode")
    print("=" * 60)
    
    # Enter main loop
    glutMainLoop()

if __name__ == "__main__":
    main()
