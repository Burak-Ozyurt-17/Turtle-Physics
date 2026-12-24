# PHYSICS SIMULATION by Burak_17
#
# This is an experimental project with a main goal of creating an accurate
# physics simulation with built-in turtle package. This project is designed 
# to be as robust as possible for being useful in different scenerios. 
#
# Keybindings:
#
# w to turn trail of the objects on/off
# n to toggle name label of the objects
# a to toggle acceleration label and indicative arrow of the objects
# v to toggle velocity label and indicative arrow of the objects
# p to toggle the coordinates label of the objects
# r to reset the simulation
# q to exit the simulation
# Space Key to pause/unpause simulation
# Up/Down keys to change the simulation speed
#
# Simulation uses radians mode by default.
#
# You can import a custom configuration file by changing the configuration_file variable.

import math
import json
import time
import turtle

configuration_file = "configuration.json"

# The set of entities on the simulation
entities = []

# Initial state of the bodies
initial_state = []

height = 900
width = 900

FPS = 60
user_speed_factor = 1.0
global_speed_factor = 5.0

# The possible speed values that can be controlled by Up/Down arrows
speed_values = (0.1, 0.25, 0.5, 1, 2, 5, 10, 50)

t = 0.00
g = 9.807

running = True
gravity = True

active_label = "name"

# The screen turtle object
window = turtle.Screen()
window.colormode(255)
window.bgcolor(18, 18, 18)
window.screensize(width,height)
window.tracer(0)

# The box that the simulation takes place in
borders = turtle.Turtle()
borders.shape("square")
borders.shapesize(45, 45)
borders.color("black")
borders.penup()
borders.stamp()
borders.hideturtle()

# The time label on the top right 
time_label = turtle.Turtle()
time_label.hideturtle()
time_label.penup()
time_label.color("white")
time_label.goto(width/2, height/2)
time_label.write("Time: 0s", align="right", font=("Courier", 16, "bold"))

# The speed factor label on the top left
speed_label = turtle.Turtle()
speed_label.hideturtle()
speed_label.penup()
speed_label.color("white")
speed_label.goto(-width/2, height/2)
speed_label.write(f"Simulation speed: {user_speed_factor}x", align="left", font=("Courier", 16, "bold"))


# Loads the simulation configuration based on the given configuration file
def load_configuration():
  global entities, gravity, object_trails, active_label
  entities = []

  with open(configuration_file) as config_file:
    config = json.load(config_file)

  gravity = config["gravity"]
  active_label = config["active_label"]

  for item in config["entities"]:
    body = Body(
      mass = item["mass"],
      shape = item["shape"],
      label = item["label"],
      initial_pos = tuple(item.get("initial_pos", (0, 0))),
      color = item.get("color", "red"),
      size = tuple(item.get("size", (2, 2))),
      elasticity = item.get("elasticity", 1),
    )

    velocity = item.get("velocity", {})
    if velocity:
      body.velocity = Vector(
        magnitude = velocity.get("magnitude"),
        direction = velocity.get("direction")
      )
  
    acceleration = item.get("acceleration", {})
    if acceleration:
      body.acceleration = Vector(
        magnitude = acceleration.get("magnitude"),
        direction = acceleration.get("direction")
      )

    entities.append(body)
  initial_render()
  

# The Vector class which is mainly used for acceleration, velocity, displacement etc.
class Vector:
  def __init__(self, magnitude=0.0, direction=0.0):
    self.magnitude = magnitude
    self.direction = direction

  @property
  def x_component(self):
    return self.magnitude * math.cos(self.direction)
  
  @property
  def y_component(self):
    return self.magnitude * math.sin(self.direction)


# The Body class 
class Body:
  def __init__(self, mass = 1, label="Object", shape="circle", size=(2,2), color="red", elasticity = 1, position=None, velocity=None, acceleration=None, initial_pos=(0,0)) :
    self.mass = mass
    self.color = color
    self.label_object = turtle.Turtle()
    self.label_object.color("white")
    self.label_object.penup()
    self.label_object.hideturtle()
    self.velocity_vector_object = turtle.Turtle()
    self.velocity_vector_object.color("red")
    self.velocity_vector_object.hideturtle()
    self.acceleration_vector_object = turtle.Turtle()
    self.acceleration_vector_object.color("green")
    self.acceleration_vector_object.hideturtle()
    self.body = turtle.Turtle()
    self.label = label
    self.shape = shape
    self.size = size
    self.elasticity = elasticity
    self.position = position if position is not None else Vector()
    self.velocity = velocity if velocity is not None else Vector()
    if gravity:
      self.acceleration = acceleration if acceleration is not None else Vector(g, -math.pi/2)
    else: 
      self.acceleration = acceleration if acceleration is not None else Vector()

    self.initial_pos = initial_pos
  
  @property
  def hitbox(self):
    x, y = self.body.pos()
    width, height = self.body.shapesize()[:2]

    return [[x + width * 10, x - width * 10],
            [y + height * 10, y - height * 10]]


# Creates a new vector based on the given x and y components
def create_vector(x_component, y_component):
  magnitude = math.hypot(x_component, y_component)
  direction = math.atan2(y_component, x_component)

  return Vector(magnitude=magnitude,direction=direction)

# Sums or subtracts two vector.
def sum_vectors(vectors, operation="sum"):
  x_component = 0
  y_component = 0
  for vector in vectors:
    if operation == "subtract":
      x_component -= vector.x_component
      y_component -= vector.y_component
    else:
      x_component += vector.x_component
      y_component += vector.y_component
  return create_vector(x_component, y_component)


# Multiplies the given scalar with the vector
def scale_vector(vector, scalar):
  return Vector(vector.magnitude * scalar, vector.direction)


# Takes the dot product of two vectors
def dot_product(v1, v2):
  return v1.magnitude * v2.magnitude * math.cos(v1.direction - v2.direction)


# v_f = v_0 + a*t
def final_v(body, delta_t):  
  return sum_vectors((body.velocity, scale_vector(body.acceleration, delta_t)))


# Δs = v_0 * t + 1/2(at²)
def delta_s(body, delta_t):  
  return sum_vectors((scale_vector(body.velocity, delta_t), scale_vector(body.acceleration, 1/2 * delta_t ** 2)))


def initial_render():
  print("Started rendering")
  for entity in entities:
    body = entity.body
    body.shape(entity.shape)
    body.shapesize(*entity.size)
    body.color(entity.color)
    body.teleport(*entity.initial_pos)
    entity.position = create_vector(*entity.initial_pos)

    print(f"Rendered {entity.label}")


# Checks wheter a given body collides with the screen boundries or other bodies
def collision_check(body):

  screen_borders = [[width/2, -width/2],
                    [height/2, -height/2]]    

  collision_list = []

  for n, (body_bounds, screen_bounds) in enumerate(zip(body.hitbox, screen_borders)):
    body_max, body_min = body_bounds
    screen_max, screen_min = screen_bounds

    if body_max >= screen_max or body_min <= screen_min:
      if n % 2 == 0: 
        collision_list.append("LR")
      else:
        collision_list.append("TB")

  for entity in entities:
    if entity == body:
      continue
    
    shape = entity.body.shape()
    overlaps = True

    for body_bounds, entity_bounds in zip(body.hitbox, entity.hitbox):
      body_max, body_min = body_bounds
      entity_max, entity_min = entity_bounds 
      
      if shape == "square":
        if body_max <= entity_min or body_min >= entity_max:
          overlaps = False

      elif shape == "circle":
        if body.body.distance(entity.body) > (body.body.shapesize()[0] + entity.body.shapesize()[0]) * 10:
          overlaps = False
      
    if overlaps: 
      collision_list.append(entity)

  return collision_list if len(collision_list) != 0 else None


# Implemented CCD (Continious Collision Detection) approach for the wall collisions
def collision_response(entity, collision_list, delta_t):
  handled = False
  threshold = 1.0
  for collision_with in collision_list:
    if isinstance(collision_with, str):
      r = entity.body.shapesize()[0] * 10
 
      if collision_with == "LR":
        vx = entity.velocity.x_component
        x = entity.position.x_component

        if vx == 0 or (vx < 0) != (x < 0):
          continue

        if vx < 0:
          b = -width/2 + r - x       
        else:
          b = width/2 - r - x
        
        dx = delta_s(entity, delta_t).x_component

        # Time of collision
        t_c = min(max(b * delta_t / dx, 0), delta_t) if dx != 0 else 0
        
        entity.position = sum_vectors((entity.position , delta_s(entity, t_c)))
        entity.position = create_vector(b + x, entity.position.y_component)
        entity.velocity = final_v(entity, t_c)
        entity.body.goto(entity.position.x_component, entity.position.y_component)

        entity.velocity = create_vector(-entity.velocity.x_component * entity.elasticity, entity.velocity.y_component)
        entity.position = sum_vectors((entity.position, delta_s(entity, delta_t - t_c)))
        entity.velocity = final_v(entity, delta_t - t_c)
        entity.body.goto(entity.position.x_component, entity.position.y_component)
        handled = True

      elif collision_with == "TB":
        vy = entity.velocity.y_component
        y = entity.position.y_component

        if vy == 0 or (vy < 0) != (y < 0):
          continue

        if vy < 0:
          b = -height/2 + r - y        
        else:
          b = height/2 - r - y
        
        dy = delta_s(entity, delta_t).y_component

        # Time of collision
        t_c = min(max(b * delta_t / dy, 0), delta_t) if dy != 0 else 0
        
        entity.position = sum_vectors((entity.position , delta_s(entity, t_c)))
        entity.position = create_vector(entity.position.x_component, b + y)
        entity.velocity = final_v(entity, t_c)
        entity.body.goto(entity.position.x_component, entity.position.y_component)

        entity.velocity = create_vector(entity.velocity.x_component, -entity.velocity.y_component * entity.elasticity)
        if abs(entity.velocity.y_component) < threshold:
          entity.velocity = create_vector(entity.velocity.x_component, 0)
        entity.position = sum_vectors((entity.position, delta_s(entity, delta_t - t_c)))
        entity.velocity = final_v(entity, delta_t - t_c)
        entity.body.goto(entity.position.x_component, entity.position.y_component)
        handled = True

    elif isinstance(collision_with, Body):
      if collision_with.body.shape() == "circle":
        ctc_1 = sum_vectors((entity.position, collision_with.position), "subtract")
        ctc_2 = scale_vector(ctc_1, -1)
            
        temp_vector_1 = Vector((2 * collision_with.mass) / (entity.mass + collision_with.mass) * dot_product(sum_vectors((entity.velocity, collision_with.velocity), "subtract"), ctc_1) / ctc_1.magnitude ** 2 * ctc_1.magnitude * entity.elasticity, ctc_1.direction)
           
        temp_vector_2 = Vector((2 * entity.mass) / (entity.mass + collision_with.mass) * dot_product(sum_vectors((collision_with.velocity, entity.velocity), "subtract"), ctc_2) / ctc_2.magnitude ** 2 * ctc_2.magnitude * collision_with.elasticity, ctc_2.direction)

        entity.velocity = sum_vectors((entity.velocity, temp_vector_1), "subtract")
            
        collision_with.velocity = sum_vectors((collision_with.velocity, temp_vector_2), "subtract")

      elif collision_with.body.shape() == "square":
        entity.velocity.direction *= -1
  
  return handled

def render_frame(): 
  global t
  if not running:
    return
  
  SPEED = global_speed_factor * user_speed_factor
  total_dt = SPEED / FPS

  MAX_STEP = 0.01
  steps = max(1, math.ceil(total_dt / MAX_STEP))
  delta_t = total_dt / steps
  
  for _ in range(steps):
    for entity in entities:
      collision_list = collision_check(entity)
    
      handled = False
      if collision_list:
        handled = collision_response(entity, collision_list, delta_t)

      if not handled:
        entity.position = sum_vectors((entity.position, delta_s(entity, delta_t)))
        entity.velocity = final_v(entity, delta_t)
        entity.body.goto(entity.position.x_component, entity.position.y_component)

  for entity in entities:
    update_label(entity)

  time_label.clear()
  time_label.write(f"Time: {round(t, 2)}s", align="right", font=("Courier", 16, "bold"))
  t += total_dt

  window.update()
  window.ontimer(render_frame, int(1000 / FPS))


# Updates the label of the entities
def update_label(entity):
  if active_label:
    label_object = entity.label_object
    label_object.clear()
    label_object.goto(entity.body.xcor(), entity.body.ycor() - (entity.size[1] * 10 + 25))

    if active_label == "name":
      text = entity.label
    elif active_label == "acceleration":
      text = f"a = {entity.acceleration.magnitude:.2f} m/s²"
      
      # Updates the acceleration arrow
      arrow = entity.acceleration_vector_object
      arrow.clear()
      arrow.showturtle()
      arrow.goto(entity.body.pos())
      arrow.setheading(math.degrees(entity.acceleration.direction))
      arrow.forward(entity.acceleration.magnitude)

    elif active_label == "velocity":
      text = f"v = {entity.velocity.magnitude:.2f} m/s"
      
      # Updates the velocity arrow
      arrow = entity.velocity_vector_object
      arrow.clear()
      arrow.showturtle()
      arrow.goto(entity.body.pos())
      arrow.setheading(math.degrees(entity.velocity.direction))
      arrow.forward(entity.velocity.magnitude)

    elif active_label == "position":
      text = (
        f"x = {entity.position.x_component:.1f}, "
        f"y = {entity.position.y_component:.1f}"
      )
    label_object.write(text, align="center", font=("Courier", 12))


# Toggles the path visibility of bodies
def toggle_pen():
  for entity in entities:
    body = entity.body
    if body.isdown():
        body.penup()
        body.clear()
    else:
        body.pendown()


# Sets up the new label on the object
def set_label(mode):
  global active_label
  active_label = None if active_label == mode else mode
  for entity in entities:
    entity.label_object.clear()
    entity.velocity_vector_object.clear()
    entity.acceleration_vector_object.clear()
    entity.velocity_vector_object.hideturtle()
    entity.acceleration_vector_object.hideturtle()


# Resets all the objects to their initial states
def reset():
  global t
  t = 0
  # Clear the leftover visuals
  for entity in entities:
    entity.label_object.clear()
    entity.velocity_vector_object.clear()
    entity.acceleration_vector_object.clear()
    entity.body.clear()
    entity.body.hideturtle()
    entity.velocity_vector_object.hideturtle()
    entity.acceleration_vector_object.hideturtle()

  load_configuration()
  print('Simulation has been reset')


# Pauses the simulation
def pause():
  global running
  running = not running
  if running:
    render_frame()
    print("Simulation unpaused")
  else:
    print("Simulation paused")


# Sets the simulation speed
def set_speed(operation):
  global user_speed_factor
  i = max(0, min(speed_values.index(user_speed_factor) + {"up": 1, "down": -1}.get(operation), len(speed_values) - 1))
  user_speed_factor = speed_values[i]
  speed_label.clear()
  speed_label.write(f"Simulation speed: {user_speed_factor}x", align="left", font=("Courier", 16, "bold"))


# Keybindings
window.onkey(toggle_pen, 'w')
window.onkey(lambda: set_label("name"), 'n')
window.onkey(lambda: set_label("acceleration"), 'a')
window.onkey(lambda: set_label("velocity"), 'v')
window.onkey(lambda: set_label("position"), 'p')
window.onkey(lambda: exit(),'q')
window.onkey(reset, 'r')
window.onkey(pause, 'space')
window.onkey(lambda:set_speed("up"), 'Up')
window.onkey(lambda:set_speed("down"), 'Down')

window.listen()

load_configuration()

# Main simulation loop
window.ontimer(render_frame, 0)
turtle.mainloop()
