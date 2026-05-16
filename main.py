import threading
import pygame
from pygame.locals import *
# 'inputs' grabs raw OS-level hardware data, bypassing window focus restrictions
# 'devices' allows us to scan what is actively plugged into the computer
from inputs import get_gamepad, devices

# ==========================================
# 1. INITIALIZATION & WINDOW CONFIGURATION
# ==========================================

# Initialize core Pygame systems (We don't initialize pygame.joystick at all!)
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Bongo Cat with Xbox Guitar")

# ==========================================
# 2. ASSET LOADING & IMAGE SCALING
# ==========================================

# Load base feline visual assets
cat_paws_down = pygame.image.load("bongo_strumming.png")
cat_left_hand = pygame.image.load("bongo_fretting.png")
cat_right_hand = pygame.image.load("bongo_none.png")

# Load additional assets for each fret button color
cat_green = pygame.image.load("bongo_fretting.png")
cat_red = pygame.image.load("bongo_fretting.png")
cat_yellow = pygame.image.load("bongo_fretting.png")
cat_blue = pygame.image.load("bongo_fretting.png")
cat_orange = pygame.image.load("bongo_fretting.png")

# Load the combined image for simultaneous strumming and fretting
cat_both = pygame.image.load("bongo_both.png")

# Scale images to fit the screen smoothly
cat_paws_down = pygame.transform.scale(cat_paws_down, (400, 300))
cat_left_hand = pygame.transform.scale(cat_left_hand, (400, 300))
cat_right_hand = pygame.transform.scale(cat_right_hand, (400, 300))
cat_green = pygame.transform.scale(cat_green, (400, 300))
cat_red = pygame.transform.scale(cat_red, (400, 300))
cat_yellow = pygame.transform.scale(cat_yellow, (400, 300))
cat_blue = pygame.transform.scale(cat_blue, (400, 300))
cat_orange = pygame.transform.scale(cat_orange, (400, 300))
cat_both = pygame.transform.scale(cat_both, (400, 300))

# ==========================================
# 3. GLOBAL DEVICE STATE & HARDWARE THREAD
# ==========================================

# Thread-safe global dictionary tracking the live mechanical state of your guitar.
# 0 = Released/Idle, 1 = Actively Pressed
guitar_state = {
    "BTN_SOUTH": 0,   # Green Fret  (A Button on generic controllers)
    "BTN_EAST": 0,    # Red Fret    (B Button)
    "BTN_NORTH": 0,   # Yellow Fret (Y Button)
    "BTN_WEST": 0,    # Blue Fret   (X Button)
    "BTN_TL": 0,      # Orange Fret (Left Bumper / LB on XInput)
    "STRUM": 0        # Strum bar status: 0 = idle, 1 = Up, -1 = Down
}

# Background thread function to monitor raw system hardware inputs
def read_guitar_hardware():
    """
    Runs indefinitely inside a separate system thread. It hooks straight into 
    the OS device tree to catch hardware changes even if the app is out of focus.
    """
    # --- CONTROLLER LOGGING SYSTEM ---
    print("\n" + "="*50)
    print(" SYSTEM HARDWARE LOG: SCANNING FOR GUITAR... ")
    print("="*50)
    
    # Scan the system hardware list specifically for gamepads or XInput devices
    if not devices.gamepads:
        print("[!] WARNING: No Xbox controllers or guitars detected by the system!")
        print("    Make sure your guitar is plugged in or properly paired.")
    else:
        print(f"[*] Success! Detected {len(devices.gamepads)} input device(s):")
        for idx, dev in enumerate(devices.gamepads):
            # Logs the structural name of the controller directly to the terminal console
            print(f"    -> Device [{idx}]: {dev.name}")
    print("="*50 + "\n")
    # ---------------------------------

    while True:
        try:
            # Block and wait until the controller reports a movement or event
            events = get_gamepad()
            for event in events:
                # Track Fret Buttons
                if event.code in ["BTN_SOUTH", "BTN_EAST", "BTN_NORTH", "BTN_WEST", "BTN_TL"]:
                    guitar_state[event.code] = event.state
                
                # Track Strum Bar (D-Pad / Hat Y-Axis)
                elif event.code == "ABS_HAT0Y":
                    # Hardware returns -1 for Up, 1 for Down depending on device drivers
                    if event.state == -1:
                        guitar_state["STRUM"] = 1   # Strum Up
                    elif event.state == 1:
                        guitar_state["STRUM"] = -1  # Strum Down
                    else:
                        guitar_state["STRUM"] = 0   # Released back to center neutral
        except Exception:
            # Silently pass errors (like temporary hardware disconnects) to prevent a crash
            pass

# Start the background hardware listener thread
hardware_thread = threading.Thread(target=read_guitar_hardware, daemon=True)
hardware_thread.start()

# ==========================================
# 4. MAIN ENGINE APPLICATION LOOP
# ==========================================

running = True
clock = pygame.time.Clock()

# Main Game Loop
while running:
    # Process standard window events (like clicking the desktop 'X' close button)
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False

    # Clear the screen canvas to pure white before drawing the new frame
    screen.fill((255, 255, 255))

    # Evaluate simplified boolean flags from our background thread's hardware updates
    fret_pressed = (guitar_state["BTN_SOUTH"] or 
                    guitar_state["BTN_EAST"] or 
                    guitar_state["BTN_NORTH"] or 
                    guitar_state["BTN_WEST"] or 
                    guitar_state["BTN_TL"])
    
    strum_pressed = (guitar_state["STRUM"] != 0)

    # --- BONGO CAT RENDERING PRIORITY ENGINE ---
    # Case A: Fret and Strum are both actively held down at the same time
    if fret_pressed and strum_pressed:
        screen.blit(cat_both, (200, 150))
        
    # Case B: Only fretting buttons are being touched or held
    elif fret_pressed:
        if guitar_state["BTN_SOUTH"]:
            screen.blit(cat_green, (200, 150))
        elif guitar_state["BTN_EAST"]:
            screen.blit(cat_red, (200, 150))
        elif guitar_state["BTN_NORTH"]:
            screen.blit(cat_yellow, (200, 150))
        elif guitar_state["BTN_WEST"]:
            screen.blit(cat_blue, (200, 150))
        elif guitar_state["BTN_TL"]:
            screen.blit(cat_orange, (200, 150))
            
    # Case C: Only hitting the strum bar (Open note strumming)
    elif strum_pressed:
        screen.blit(cat_paws_down, (200, 150))
        
    # Case D: Completely idle state (No inputs detected)
    else:
        screen.blit(cat_right_hand, (200, 150))

    # Push rendered frame changes out to the physical display window
    pygame.display.flip()
    
    # Clamp execution to 30 frames per second to save system resource overhead
    clock.tick(30)

# Gracefully detach hooks and shutdown pygame systems upon exiting the loop
pygame.quit()