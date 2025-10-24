# Task 1: House with Rainfall - Complete Code Explanation

## Overview
This program creates an animated scene with a house, falling rain, trees, and a sun/moon. You can control the wind direction and switch between day and night modes.

---

## Table of Contents
1. [Imports and Setup](#imports-and-setup)
2. [Colors and Constants](#colors-and-constants)
3. [Data Structures](#data-structures)
4. [Global State](#global-state)
5. [Background Elements](#background-elements)
6. [House Rendering](#house-rendering)
7. [Rain System](#rain-system)
8. [Background Controller](#background-controller)
9. [Input Handling](#input-handling)
10. [Main Application](#main-application)

---

## Imports and Setup

```python
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math
```

**What this does:**
- **OpenGL libraries**: These are the tools we use to draw graphics on the screen
- **random**: Helps us create random positions and colors
- **time**: Tracks how much time has passed for smooth animations
- **math**: Used for calculations like circles (sun/moon) and angles

---

## Colors and Constants

```python
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
```

**What this does:**
- Sets the size of our window to 800 pixels wide and 600 pixels tall

```python
DAY_COLOR = [0.53, 0.81, 0.92]      # Light blue
NIGHT_COLOR = [0.05, 0.05, 0.15]    # Dark blue
```

**What this does:**
- Colors are defined as [Red, Green, Blue] values from 0.0 to 1.0
- DAY_COLOR is light blue (like a daytime sky)
- NIGHT_COLOR is very dark blue (like a night sky)

```python
WALL_COLOR = [0.95, 0.90, 0.75]     # Beige/cream
ROOF_COLOR = [0.6, 0.2, 0.2]        # Dark red
DOOR_COLOR = [0.2, 0.1, 0.05]       # Very dark brown
WINDOW_COLOR = [1.0, 0.95, 0.4]     # Bright yellow
```

**What this does:**
- Defines colors for different parts of the house
- These colors stay the same whether it's day or night

```python
RAIN_SPEED = 0.5
WIND_CHANGE_RATE = 0.005
MAX_WIND_ANGLE = 0.05
NUM_RAINDROPS = 100
```

**What this does:**
- **RAIN_SPEED**: How fast raindrops fall (0.5 units per second)
- **WIND_CHANGE_RATE**: How quickly wind changes when you press arrow keys
- **MAX_WIND_ANGLE**: Maximum angle the rain can bend (prevents unrealistic bending)
- **NUM_RAINDROPS**: Total number of raindrops on screen at once

---

## Data Structures

### Raindrop Class

```python
class Raindrop:
    def __init__(self):
        self.x = random.uniform(-1.0, 1.0)
        self.y = random.uniform(0.5, 1.5)
        self.speed = RAIN_SPEED + random.uniform(-0.1, 0.1)
        self.length = 0.05
```

**What this does:**
- Creates a blueprint for a single raindrop
- **self.x**: Random horizontal position (left to right across screen)
- **self.y**: Random vertical position (starts above the screen)
- **self.speed**: How fast this specific drop falls (slightly randomized for variety)
- **self.length**: How long the raindrop line is (0.05 units)

**In simple terms:** Think of this as a recipe card that describes what information each raindrop needs to remember about itself.

---

## Global State

```python
app_state = {
    'last_time': time.time()
}
```

**What this does:**
- Keeps track of the last time we updated the animation
- Used to calculate how much time has passed between frames

```python
rain_state = {
    'drops': [],
    'wind_offset': 0.0
}
```

**What this does:**
- **drops**: A list that will hold all our raindrop objects
- **wind_offset**: How much the rain is bent by wind (0 = straight down, positive = bent right, negative = bent left)

```python
background_state = {
    'current_color': NIGHT_COLOR.copy(),
    'target_color': NIGHT_COLOR.copy(),
    'transition_speed': BACKGROUND_TRANSITION_SPEED
}
```

**What this does:**
- **current_color**: The background color right now
- **target_color**: The color we're transitioning to (day or night)
- **transition_speed**: How fast the color changes

**In simple terms:** This creates a smooth fade between day and night instead of an instant switch.

```python
house_vertices = {
    'walls': [(-0.4, -0.6), (0.4, -0.6), ...],
    'roof': [(-0.5, 0.0), (0.5, 0.0), (0.0, 0.4)],
    'door': [...],
    'windows': [...]
}
```

**What this does:**
- Stores the coordinates (positions) of all the house parts
- Each coordinate is (x, y) where x is horizontal and y is vertical
- Values range from -1.0 (left/bottom) to 1.0 (right/top)

---

## Background Elements

### Drawing the Sun

```python
def draw_sun():
    glColor3f(*SUN_YELLOW)
    center_x, center_y = 0.7, 0.7
    radius = 0.15
    num_segments = 30
```

**What this does:**
- Sets the color to yellow
- Places the sun at position (0.7, 0.7) - upper right area
- Makes it 0.15 units in radius
- Uses 30 triangular segments to make a circle

```python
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
```

**What this does:**
- Draws 30 triangles arranged in a circle to create the sun
- Each triangle has one point at the center and two points on the edge
- Uses trigonometry (cos and sin) to calculate points around a circle

**In simple terms:** Imagine cutting a pizza into 30 slices - each slice is a triangle that together forms a circle.

### Drawing the Moon

```python
def draw_moon():
    # Similar to draw_sun but with white color and different position
    center_x, center_y = -0.7, 0.7  # Upper left
```

**What this does:**
- Same technique as the sun but positioned in the upper left
- Uses white color instead of yellow

### Drawing Trees

```python
def draw_tree(x, y, scale=1.0):
    # Tree trunk
    trunk_width = 0.03 * scale
    trunk_height = 0.15 * scale
```

**What this does:**
- **x, y**: Where to place the tree
- **scale**: How big to make the tree (1.0 = normal size, 0.8 = 80% size)
- Calculates trunk dimensions based on scale

```python
    glBegin(GL_TRIANGLES)
    glVertex2f(x - trunk_width, y)
    glVertex2f(x + trunk_width, y)
    glVertex2f(x + trunk_width, y + trunk_height)
    # ... more vertices
    glEnd()
```

**What this does:**
- Draws the trunk as a rectangle (made of 2 triangles)
- Then draws green triangular foliage on top

```python
def draw_trees():
    draw_tree(-0.8, -0.6, 0.8)
    draw_tree(-0.65, -0.6, 0.9)
    # ... more trees
```

**What this does:**
- Calls draw_tree multiple times to create a forest
- Places 3 trees on the left and 3 on the right
- Each tree has slightly different size and position for variety

---

## House Rendering

### Drawing the House

```python
def draw_house():
    # Draw filled walls (background)
    glColor3f(*WALL_COLOR)
    glBegin(GL_TRIANGLES)
    glVertex2f(-0.4, -0.6)
    glVertex2f(0.4, -0.6)
    glVertex2f(0.4, 0.0)
    # ... more vertices
    glEnd()
```

**What this does:**
- First draws a filled beige rectangle for the walls
- Uses two triangles to make the rectangle

```python
    # Draw wall outline
    glColor3f(*WALL_OUTLINE)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(-0.4, -0.6)
    glVertex2f(0.4, -0.6)
    glVertex2f(0.4, 0.0)
    glVertex2f(-0.4, 0.0)
    glEnd()
```

**What this does:**
- Draws a dark outline around the walls
- GL_LINE_LOOP connects all points in a loop

```python
    # Draw roof (filled triangle)
    glColor3f(*ROOF_COLOR)
    glBegin(GL_TRIANGLES)
    for vertex in house_vertices['roof']:
        glVertex2f(*vertex)
    glEnd()
```

**What this does:**
- Draws a red triangular roof
- Then adds an outline around it

```python
    # Draw windows with cross pattern
    for window in house_vertices['windows']:
        # Draw filled window
        glBegin(GL_TRIANGLES)
        # ... draw window
        glEnd()
        
        # Draw window cross
        glBegin(GL_LINES)
        # Vertical line
        mid_x = (window[0][0] + window[1][0]) / 2
        glVertex2f(mid_x, window[0][1])
        glVertex2f(mid_x, window[2][1])
        # Horizontal line
        # ...
        glEnd()
```

**What this does:**
- Draws each window as a yellow rectangle
- Adds a cross pattern (like window panes) by drawing vertical and horizontal lines through the middle

**In simple terms:** The house is built in layers - first the filled shapes, then the outlines, then the details.

---

## Rain System

### Initializing Rain

```python
def init_rain(num_drops):
    rain_state['drops'] = [Raindrop() for _ in range(num_drops)]
```

**What this does:**
- Creates 100 raindrop objects
- Each raindrop starts at a random position

**In simple terms:** This is like releasing 100 raindrops into the sky at random positions.

### Updating Rain

```python
def update_rain(delta_time):
    for drop in rain_state['drops']:
        drop.y -= drop.speed * delta_time
        
        if drop.y < -1.0:
            drop.y = 1.0
            drop.x = random.uniform(-1.0, 1.0)
```

**What this does:**
- **delta_time**: Time since last update (ensures smooth animation regardless of computer speed)
- **drop.y -= drop.speed * delta_time**: Moves the raindrop down
- **if drop.y < -1.0**: If raindrop falls off the bottom of the screen...
- **drop.y = 1.0**: Reset it to the top
- **drop.x = random.uniform(...)**: Give it a new random horizontal position

**In simple terms:** Raindrops fall down. When they hit the bottom, they teleport back to the top at a new position.

### Drawing Rain

```python
def draw_rain():
    glColor3f(*RAIN_COLOR)
    glLineWidth(2.0)
    glBegin(GL_LINES)
    for drop in rain_state['drops']:
        wind_offset = rain_state['wind_offset']
        
        x_top = drop.x
        y_top = drop.y
```

**What this does:**
- Sets rain color and line thickness
- For each raindrop, gets its top position

```python
        # Calculate bottom position maintaining exact drop length
        horizontal_offset = wind_offset
        drop_length_squared = drop.length * drop.length
        horizontal_squared = horizontal_offset * horizontal_offset
        
        if horizontal_squared < drop_length_squared:
            vertical_offset = math.sqrt(drop_length_squared - horizontal_squared)
        else:
            vertical_offset = drop.length
            horizontal_offset = 0
```

**What this does:**
- Uses the Pythagorean theorem: a² + b² = c²
- **c** (drop.length) is the raindrop length (always 0.05)
- **a** (horizontal_offset) is how much wind bends it sideways
- **b** (vertical_offset) is calculated to keep the total length constant

**In simple terms:** Imagine a raindrop as a stick. If you tilt the stick sideways, it doesn't get longer - it just angles. This math ensures the raindrop stays the same length when bent by wind.

```python
        x_bottom = drop.x + horizontal_offset
        y_bottom = drop.y - vertical_offset
        
        glVertex2f(x_top, y_top)
        glVertex2f(x_bottom, y_bottom)
    glEnd()
```

**What this does:**
- Calculates the bottom position of the raindrop
- Draws a line from top to bottom

### Adjusting Wind

```python
def adjust_wind(direction):
    new_offset = rain_state['wind_offset'] + (direction * WIND_CHANGE_RATE)
    rain_state['wind_offset'] = max(-MAX_WIND_ANGLE, min(MAX_WIND_ANGLE, new_offset))
```

**What this does:**
- **direction**: Either -1 (left) or +1 (right)
- Adds a small amount to the wind offset
- **max(-MAX_WIND_ANGLE, min(MAX_WIND_ANGLE, new_offset))**: Clamps the value between -0.05 and 0.05

**In simple terms:** When you press an arrow key, the wind increases a tiny bit in that direction. But it stops increasing once it reaches the maximum realistic angle.

---

## Background Controller

### Updating Background

```python
def update_background(delta_time):
    current = background_state['current_color']
    target = background_state['target_color']
    speed = background_state['transition_speed']
    
    for i in range(3):
        diff = target[i] - current[i]
        if abs(diff) > 0.001:
            current[i] += diff * speed * delta_time
```

**What this does:**
- Gradually changes the current color toward the target color
- Does this for each color component (Red, Green, Blue)
- **diff**: How different the current color is from the target
- **current[i] += diff * speed * delta_time**: Moves current color closer to target

**In simple terms:** Instead of instantly switching from night to day, this creates a smooth fade. It's like slowly turning up a dimmer switch.

### Setting Day/Night Mode

```python
def set_day_mode():
    background_state['target_color'] = DAY_COLOR.copy()

def set_night_mode():
    background_state['target_color'] = NIGHT_COLOR.copy()
```

**What this does:**
- Changes the target color to either day or night
- The update_background function will then gradually transition to this color

### Applying Background

```python
def apply_background():
    glClearColor(*background_state['current_color'], 1.0)
```

**What this does:**
- Sets the background color of the window
- The last parameter (1.0) is the alpha (transparency) - 1.0 means fully opaque

---

## Input Handling

### Keyboard Handler

```python
def keyboard_handler(key, x, y):
    if key == b'd' or key == b'D':
        set_day_mode()
    elif key == b'n' or key == b'N':
        set_night_mode()
```

**What this does:**
- **key**: Which key was pressed
- **b'd'**: The letter 'd' (b means "bytes" - a technical requirement)
- When 'D' is pressed, switch to day mode
- When 'N' is pressed, switch to night mode

### Special Keys Handler

```python
def special_handler(key, x, y):
    if key == GLUT_KEY_LEFT:
        adjust_wind(-1)
    elif key == GLUT_KEY_RIGHT:
        adjust_wind(1)
```

**What this does:**
- Handles special keys like arrow keys
- **GLUT_KEY_LEFT**: Left arrow key
- **adjust_wind(-1)**: Bend rain to the left
- **adjust_wind(1)**: Bend rain to the right

---

## Main Application

### Display Function

```python
def display():
    apply_background()
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
```

**What this does:**
- **apply_background()**: Set the background color
- **glClear(...)**: Clear the screen (like erasing a whiteboard)
- **glLoadIdentity()**: Reset the drawing position

```python
    is_day = background_state['target_color'] == DAY_COLOR
    
    if is_day:
        draw_sun()
    else:
        draw_moon()
```

**What this does:**
- Checks if we're in day mode
- Draws sun if day, moon if night

```python
    draw_trees()
    draw_house()
    draw_rain()
    
    glutSwapBuffers()
```

**What this does:**
- Draws all the elements in order (back to front)
- **glutSwapBuffers()**: Shows the completed frame on screen

**In simple terms:** This function is called 60 times per second. Each time, it erases the screen and redraws everything in the new positions.

### Timer Function

```python
def timer(value):
    current_time = time.time()
    delta_time = current_time - app_state['last_time']
    app_state['last_time'] = current_time
```

**What this does:**
- Gets the current time
- Calculates how much time passed since last frame
- Updates the last_time for next frame

```python
    update_rain(delta_time)
    update_background(delta_time)
    
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)
```

**What this does:**
- Updates rain positions
- Updates background color transition
- **glutPostRedisplay()**: Tells OpenGL to call display() again
- **glutTimerFunc(16, timer, 0)**: Schedule this function to run again in 16 milliseconds (about 60 times per second)

**In simple terms:** This is the heartbeat of the animation. It runs 60 times per second, updating positions and triggering redraws.

### Initialization

```python
def init():
    init_rain(NUM_RAINDROPS)
    
    background_state['current_color'] = NIGHT_COLOR.copy()
    background_state['target_color'] = NIGHT_COLOR.copy()
    
    app_state['last_time'] = time.time()
```

**What this does:**
- Creates all the raindrops
- Sets initial background to night
- Records the starting time

```python
    glEnable(GL_LINE_SMOOTH)
    glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
```

**What this does:**
- Enables anti-aliasing (makes lines look smoother, not jagged)
- Enables blending (for transparency effects)

### Main Function

```python
def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 1: House with Rainfall")
```

**What this does:**
- **glutInit()**: Initialize the OpenGL system
- **glutInitDisplayMode(...)**: Set up how the window will work (colors, double buffering, depth)
- **glutInitWindowSize(...)**: Set window size
- **glutInitWindowPosition(...)**: Set where window appears on screen
- **glutCreateWindow(...)**: Create the window with a title

```python
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-1, 1, -1, 1, -1, 1)
    glMatrixMode(GL_MODELVIEW)
```

**What this does:**
- Sets up the coordinate system
- **glOrtho(-1, 1, -1, 1, -1, 1)**: Makes coordinates go from -1 to 1 in all directions
- This means (0, 0) is the center of the screen

```python
    glutDisplayFunc(display)
    glutKeyboardFunc(keyboard_handler)
    glutSpecialFunc(special_handler)
    glutTimerFunc(0, timer, 0)
```

**What this does:**
- Registers callback functions (tells OpenGL which functions to call for different events)
- **glutDisplayFunc(display)**: Call display() when window needs redrawing
- **glutKeyboardFunc(keyboard_handler)**: Call keyboard_handler() when a key is pressed
- **glutSpecialFunc(special_handler)**: Call special_handler() for arrow keys
- **glutTimerFunc(0, timer, 0)**: Start the timer immediately

```python
    init()
    glutMainLoop()
```

**What this does:**
- **init()**: Set up initial state
- **glutMainLoop()**: Start the program and keep it running until window is closed

**In simple terms:** This is like starting a car - it initializes everything, starts the engine (main loop), and keeps running until you turn it off.

---

## How It All Works Together

1. **Program starts**: main() creates the window and sets everything up
2. **Initialization**: init() creates 100 raindrops and sets the initial state
3. **Animation loop begins**: timer() runs 60 times per second
4. **Each frame**:
   - timer() calculates time passed
   - update_rain() moves all raindrops down
   - update_background() gradually changes sky color
   - display() erases screen and redraws everything
5. **User interaction**:
   - Press arrow keys → adjust_wind() bends the rain
   - Press D/N → set_day_mode() or set_night_mode() changes sky color
6. **Loop continues** until you close the window

**The magic**: By updating positions slightly and redrawing 60 times per second, we create the illusion of smooth motion - just like a flip book or movie!
