"""
Task 2: Amazing Box with Interactive Points
OpenGL application with movable points that can be spawned, controlled, and animated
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
BLACK = [0.0, 0.0, 0.0]
WHITE = [1.0, 1.0, 1.0]

# Boundaries
BOUNDARY = {
    'left': -0.9,
    'right': 0.9,
    'top': 0.9,
    'bottom': -0.9
}

# Animation speeds
BASE_POINT_SPEED = 0.3

# Limits
MIN_SPEED_MULTIPLIER = 0.1
MAX_SPEED_MULTIPLIER = 5.0
SPEED_CHANGE_FACTOR = 1.1

# ============================================================================
# DATA STRUCTURES
# ============================================================================

class Point:
    """Represents an interactive point with position, velocity, and color"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        
        # Random diagonal direction
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        dx, dy = random.choice(directions)
        self.vx = dx * BASE_POINT_SPEED
        self.vy = dy * BASE_POINT_SPEED
        
        # Random color with minimum brightness
        self.color = [
            random.uniform(0.3, 1.0),
            random.uniform(0.3, 1.0),
            random.uniform(0.3, 1.0)
        ]
        self.original_color = self.color.copy()

# ============================================================================
# GLOBAL STATE
# ============================================================================

# Application state
app_state = {
    'window_width': WINDOW_WIDTH,
    'window_height': WINDOW_HEIGHT,
    'last_time': time.time()
}

# Point state
point_state = {
    'points': [],
    'speed_multiplier': 1.0,
    'is_blinking': False,
    'blink_timer': 0.0,
    'is_frozen': False
}

# ============================================================================
# POINT SYSTEM
# ============================================================================

def spawn_point(x, y):
    """Create new point with random color and diagonal direction"""
    # Clamp coordinates to boundary
    x = max(BOUNDARY['left'], min(BOUNDARY['right'], x))
    y = max(BOUNDARY['bottom'], min(BOUNDARY['top'], y))
    
    point = Point(x, y)
    point_state['points'].append(point)
    return point

def draw_points():
    """Render all points"""
    glPointSize(8.0)
    glBegin(GL_POINTS)
    for point in point_state['points']:
        glColor3f(*point.color)
        glVertex2f(point.x, point.y)
    glEnd()

def draw_boundary():
    """Render boundary box"""
    glColor3f(*WHITE)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(BOUNDARY['left'], BOUNDARY['bottom'])
    glVertex2f(BOUNDARY['right'], BOUNDARY['bottom'])
    glVertex2f(BOUNDARY['right'], BOUNDARY['top'])
    glVertex2f(BOUNDARY['left'], BOUNDARY['top'])
    glEnd()

def handle_collision(point):
    """Handle boundary collisions for a point"""
    # Check left/right boundaries
    if point.x <= BOUNDARY['left'] or point.x >= BOUNDARY['right']:
        point.vx = -point.vx
        # Clamp position
        point.x = max(BOUNDARY['left'], min(BOUNDARY['right'], point.x))
    
    # Check top/bottom boundaries
    if point.y <= BOUNDARY['bottom'] or point.y >= BOUNDARY['top']:
        point.vy = -point.vy
        # Clamp position
        point.y = max(BOUNDARY['bottom'], min(BOUNDARY['top'], point.y))

def update_points(delta_time):
    """Update all point positions"""
    multiplier = point_state['speed_multiplier']
    for point in point_state['points']:
        # Update position
        point.x += point.vx * multiplier * delta_time
        point.y += point.vy * multiplier * delta_time
        
        # Handle collisions
        handle_collision(point)

# ============================================================================
# SPEED CONTROL
# ============================================================================

def increase_speed():
    """Increase speed multiplier"""
    point_state['speed_multiplier'] *= SPEED_CHANGE_FACTOR
    point_state['speed_multiplier'] = min(point_state['speed_multiplier'], MAX_SPEED_MULTIPLIER)

def decrease_speed():
    """Decrease speed multiplier"""
    point_state['speed_multiplier'] /= SPEED_CHANGE_FACTOR
    point_state['speed_multiplier'] = max(point_state['speed_multiplier'], MIN_SPEED_MULTIPLIER)

# ============================================================================
# BLINKING SYSTEM
# ============================================================================

def toggle_blink():
    """Toggle blinking state"""
    point_state['is_blinking'] = not point_state['is_blinking']
    
    if not point_state['is_blinking']:
        # Restore original colors
        for point in point_state['points']:
            point.color = point.original_color.copy()
        point_state['blink_timer'] = 0.0

def update_blink(delta_time):
    """Update blinking animation"""
    if not point_state['is_blinking']:
        return
    
    point_state['blink_timer'] += delta_time
    
    # Use sine wave for smooth blinking (1 second cycle)
    blink_value = (math.sin(point_state['blink_timer'] * 2 * math.pi) + 1) / 2
    
    bg_color = BLACK
    
    for point in point_state['points']:
        # Interpolate between original color and background color
        point.color = [
            point.original_color[i] * blink_value + bg_color[i] * (1 - blink_value)
            for i in range(3)
        ]

# ============================================================================
# FREEZE SYSTEM
# ============================================================================

def toggle_freeze():
    """Toggle freeze state"""
    point_state['is_frozen'] = not point_state['is_frozen']

# ============================================================================
# INPUT HANDLING
# ============================================================================

def convert_screen_to_gl(x, y):
    """Convert GLUT screen coordinates to OpenGL normalized coordinates"""
    gl_x = (x / app_state['window_width']) * 2 - 1
    gl_y = 1 - (y / app_state['window_height']) * 2
    return gl_x, gl_y

def keyboard_handler(key, x, y):
    """Handle keyboard input"""
    # Spacebar always works (freeze/unfreeze)
    if key == b' ':
        toggle_freeze()
        return
    
    # Ignore other inputs when frozen
    if point_state['is_frozen']:
        return

def special_handler(key, x, y):
    """Handle special keys (arrow keys)"""
    # Ignore when frozen
    if point_state['is_frozen']:
        return
    
    # Speed control
    if key == GLUT_KEY_UP:
        increase_speed()
    elif key == GLUT_KEY_DOWN:
        decrease_speed()

def mouse_handler(button, state, x, y):
    """Handle mouse clicks"""
    if state != GLUT_DOWN:
        return
    
    # Ignore when frozen
    if point_state['is_frozen']:
        return
    
    if button == GLUT_RIGHT_BUTTON:
        # Spawn point at click position
        gl_x, gl_y = convert_screen_to_gl(x, y)
        spawn_point(gl_x, gl_y)
    elif button == GLUT_LEFT_BUTTON:
        # Toggle blink
        toggle_blink()

# ============================================================================
# MAIN APPLICATION CALLBACKS
# ============================================================================

def display():
    """Display callback - renders the scene"""
    glClearColor(*BLACK, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    # Render boundary and points
    draw_boundary()
    draw_points()
    
    glutSwapBuffers()

def timer(value):
    """Timer callback for animations"""
    current_time = time.time()
    delta_time = current_time - app_state['last_time']
    app_state['last_time'] = current_time
    
    if not point_state['is_frozen']:
        # Update points and blinking
        update_points(delta_time)
        update_blink(delta_time)
    
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)  # ~60 FPS

# ============================================================================
# INITIALIZATION AND MAIN
# ============================================================================

def init():
    """Initialize application state"""
    # Set initial time
    app_state['last_time'] = time.time()
    
    # OpenGL settings
    glEnable(GL_POINT_SMOOTH)
    glEnable(GL_LINE_SMOOTH)
    glHint(GL_POINT_SMOOTH_HINT, GL_NICEST)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

def main():
    """Main entry point"""
    # Initialize GLUT
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(150, 150)
    glutCreateWindow(b"Task 2: Amazing Box with Interactive Points")
    
    # Set up 2D orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    
    # Register callbacks
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard_handler)
    glutSpecialFunc(special_handler)
    glutMouseFunc(mouse_handler)
    glutTimerFunc(0, timer, 0)
    
    # Initialize
    init()
    
    # Print instructions
    print("=" * 60)
    print("Task 2: Amazing Box - Controls")
    print("=" * 60)
    print("  RIGHT Click: Spawn point at cursor")
    print("  LEFT Click: Toggle blinking")
    print("  UP/DOWN Arrow: Increase/decrease speed")
    print("  SPACEBAR: Freeze/unfreeze all animations")
    print("=" * 60)
    
    # Enter main loop
    glutMainLoop()

if __name__ == "__main__":
    main()
