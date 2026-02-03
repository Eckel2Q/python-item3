# main.py
import pygame, win32api, win32gui, win32con, time
import math

width = win32api.GetSystemMetrics(0)
height = win32api.GetSystemMetrics(1)
screen = pygame.display.set_mode((width, height), pygame.NOFRAME)
hwnd = pygame.display.get_wm_info()["window"]

# Make window transparent and always on top
win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE,
                      win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | win32con.WS_EX_LAYERED)
win32gui.SetLayeredWindowAttributes(hwnd, 0, 200, win32con.LWA_ALPHA)  # Semi-transparent
win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, 
                     win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)

pygame.init()
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)



class StepGraph:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.points = []  # List of (rx, ry) tuples for data points (relative to graph pos)
        self.dragging_point = False
        self.moving_graph = False
        self.resizing_graph = False
        self.drag_index = -1
        self.hover_index = -1
        
        # Interaction state
        self.last_mouse_pos = (0, 0)
        self.click_start_pos = (0, 0)
        self.is_potential_click = False
        
        # Graph styling
        self.bg_color = (40, 40, 40, 100)  # Semi-transparent background
        self.line_color = (0, 255, 100, 200)  # Green line
        self.point_color = (255, 100, 100, 255)  # Red points
        self.grid_color = (100, 100, 100, 80)  # Light gray grid
        self.hover_color = (255, 255, 0, 255)  # Yellow for hover
        self.resize_handle_color = (200, 200, 255, 200)
        self.resize_handle_size = 15
        
        # Initialize with some sample data
        self.add_sample_data()
    
    def add_sample_data(self):
        """Add some initial data points"""
        for i in range(5):
            # Store as relative coordinates
            rx_pos = (i + 1) * (self.width // 6)
            ry_pos = self.height // 2 + math.sin(i) * 50
            self.points.append((rx_pos, ry_pos))
    
    def draw_grid(self, surface):
        """Draw background grid"""
        # Vertical lines
        for i in range(0, self.width, 50):
            start_pos = (self.x + i, self.y)
            end_pos = (self.x + i, self.y + self.height)
            pygame.draw.line(surface, self.grid_color, start_pos, end_pos, 1)
        
        # Horizontal lines
        for i in range(0, self.height, 50):
            start_pos = (self.x, self.y + i)
            end_pos = (self.x + self.width, self.y + i)
            pygame.draw.line(surface, self.grid_color, start_pos, end_pos, 1)
            
    def draw_resize_handle(self, surface):
        """Draw the resize handle in the bottom-right corner"""
        rect = (self.x + self.width - self.resize_handle_size, 
                self.y + self.height - self.resize_handle_size,
                self.resize_handle_size, self.resize_handle_size)
        pygame.draw.rect(surface, self.resize_handle_color, rect)
    
    def draw_step_line(self, surface):
        """Draw the step graph line"""
        if len(self.points) < 2:
            return
        
        # Draw step lines between points
        for i in range(len(self.points) - 1):
            rx1, ry1 = self.points[i]
            rx2, ry2 = self.points[i + 1]
            
            # Convert to absolute
            x1, y1 = self.x + rx1, self.y + ry1
            x2, y2 = self.x + rx2, self.y + ry2
            
            # Draw horizontal line
            pygame.draw.line(surface, self.line_color, (x1, y1), (x2, y1), 3)
            # Draw vertical line
            pygame.draw.line(surface, self.line_color, (x2, y1), (x2, y2), 3)
    
    def draw_points(self, surface):
        """Draw data points"""
        for i, (rx, ry) in enumerate(self.points):
            x, y = self.x + rx, self.y + ry
            color = self.hover_color if i == self.hover_index else self.point_color
            pygame.draw.circle(surface, color, (int(x), int(y)), 8)
            pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), 8, 2)


    def draw_instructions(self, surface):
        """Draw instructions for interaction"""

        instructions = """Instructions:
Click and drag points to move them
Click and drag background to move graph
Drag bottom-right corner to resize
Click empty area to add point
Delete/Backspace removes hovered point
Escape key to exit"""


        text_lines = [font.render(text,True, (255, 255, 255)) for text in instructions.splitlines()]

        for no, line in enumerate(text_lines):
            surface.blit(line, (1000,100+38*no))




    def draw(self, surface):
        """Draw the complete graph"""
        # Draw semi-transparent background
        bg_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        bg_surface.fill(self.bg_color)
        surface.blit(bg_surface, (self.x, self.y))
        
        # Draw grid
        self.draw_grid(surface)
        
        # Draw step line
        self.draw_step_line(surface)
        
        # Draw points
        self.draw_points(surface)
        
        # Draw resize handle
        self.draw_resize_handle(surface)

        # Draw instructions
        self.draw_instructions(surface)

        # Draw border
        pygame.draw.rect(surface, (200, 200, 200, 150), 
                        (self.x, self.y, self.width, self.height), 2)
    
    def get_point_at_mouse(self, mouse_pos):
        """Check if mouse is over a point"""
        mx, my = mouse_pos
        # Convert mouse to relative
        rmx, rmy = mx - self.x, my - self.y
        
        for i, (rx, ry) in enumerate(self.points):
            distance = math.sqrt((rmx - rx)**2 + (rmy - ry)**2)
            if distance <= 12:  # Point radius + some tolerance
                return i
        return -1
        
    def is_over_resize_handle(self, mouse_pos):
        mx, my = mouse_pos
        handle_rect = pygame.Rect(self.x + self.width - self.resize_handle_size, 
                                self.y + self.height - self.resize_handle_size,
                                self.resize_handle_size, self.resize_handle_size)
        return handle_rect.collidepoint(mx, my)
    
    def handle_mouse_down(self, mouse_pos):
        """Handle mouse button down"""
        self.last_mouse_pos = mouse_pos
        self.click_start_pos = mouse_pos
        
        # Check resize handle
        if self.is_over_resize_handle(mouse_pos):
            self.resizing_graph = True
            return

        # Check points
        point_index = self.get_point_at_mouse(mouse_pos)
        if point_index != -1:
            self.dragging_point = True
            self.drag_index = point_index
            return
            
        # Check graph body
        mx, my = mouse_pos
        if (self.x <= mx <= self.x + self.width and 
            self.y <= my <= self.y + self.height):
            self.is_potential_click = True
    
    def handle_mouse_up(self):
        """Handle mouse button up"""
        if self.is_potential_click and not self.moving_graph:
            # It was a click, not a drag
            # Add new point
            mx, my = self.last_mouse_pos
            # Convert to relative
            rx, ry = mx - self.x, my - self.y
            self.points.append((rx, ry))
            self.points.sort(key=lambda p: p[0])
            
        self.dragging_point = False
        self.drag_index = -1
        self.moving_graph = False
        self.resizing_graph = False
        self.is_potential_click = False
    
    def handle_mouse_motion(self, mouse_pos):
        """Handle mouse movement"""
        mx, my = mouse_pos
        dx = mx - self.last_mouse_pos[0]
        dy = my - self.last_mouse_pos[1]
        
        if self.resizing_graph:
            self.width = max(100, self.width + dx)
            self.height = max(100, self.height + dy)
        
        elif self.dragging_point and self.drag_index != -1:
            # Constrain movement to graph area
            # Convert mouse to relative
            rmx, rmy = mx - self.x, my - self.y
            new_rx = max(0, min(self.width, rmx))
            new_ry = max(0, min(self.height, rmy))
            
            self.points[self.drag_index] = (new_rx, new_ry)
            # Re-sort points by x coordinate
            self.points.sort(key=lambda p: p[0])
            # Update drag index
            for i, point in enumerate(self.points):
                if point == (new_rx, new_ry):
                    self.drag_index = i
                    break
                    
        elif self.is_potential_click:
            # Check if moved enough to start dragging graph
            dist = math.sqrt((mx - self.click_start_pos[0])**2 + (my - self.click_start_pos[1])**2)
            if dist > 5:
                self.moving_graph = True
                self.is_potential_click = False # It's a drag now
        
        if self.moving_graph:
            self.x += dx
            self.y += dy
            
        self.last_mouse_pos = mouse_pos
        
        if not (self.dragging_point or self.resizing_graph or self.moving_graph):
            # Update hover state
            self.hover_index = self.get_point_at_mouse(mouse_pos)
    
    def handle_key_down(self, key):
        """Handle keyboard input"""
        if key == pygame.K_DELETE or key == pygame.K_BACKSPACE:
            if self.hover_index != -1 and len(self.points) > 1:
                self.points.pop(self.hover_index)
                self.hover_index = -1

# Create the step graph
graph = StepGraph(100, 100, 800, 400)

# Main game loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            else:
                graph.handle_key_down(event.key)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                graph.handle_mouse_down(pygame.mouse.get_pos())
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                graph.handle_mouse_up()
        elif event.type == pygame.MOUSEMOTION:
            graph.handle_mouse_motion(pygame.mouse.get_pos())
    
    # Clear screen with transparent background
    screen.fill((0, 0, 0, 0))
    
    # Draw the graph
    graph.draw(screen)
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()